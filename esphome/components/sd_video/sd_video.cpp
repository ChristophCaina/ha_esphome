#include "sd_video.h"

#include "esphome/core/application.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"

// Image cache functions are only in the private API of LVGL 9
#include <lvgl_private.h>

#include <cstdio>
#include <cstring>

#include <esp_timer.h>

namespace esphome::sd_video {

static const char *const TAG = "sd_video";

static constexpr size_t READ_CHUNK = 32 * 1024;
static constexpr uint32_t TASK_STACK = 6144;

static inline uint32_t align16(uint32_t value) { return (value + 15) & ~15u; }

void SdVideo::setup() {
  jpeg_decode_engine_cfg_t engine_cfg{};
  engine_cfg.intr_priority = 0;
  engine_cfg.timeout_ms = 200;
  if (jpeg_new_decoder_engine(&engine_cfg, &this->decoder_) != ESP_OK) {
    this->mark_failed(LOG_STR("JPEG decoder not available"));
    return;
  }

  jpeg_decode_memory_alloc_cfg_t in_cfg{};
  in_cfg.buffer_direction = JPEG_DEC_ALLOC_INPUT_BUFFER;
  this->in_buf_ = static_cast<uint8_t *>(jpeg_alloc_decoder_mem(this->max_frame_size_, &in_cfg, &this->in_size_));

  jpeg_decode_memory_alloc_cfg_t out_cfg{};
  out_cfg.buffer_direction = JPEG_DEC_ALLOC_OUTPUT_BUFFER;
  const size_t out_wanted = align16(this->max_width_) * align16(this->max_height_) * 2;
  for (auto &buf : this->out_buf_)
    buf = static_cast<uint8_t *>(jpeg_alloc_decoder_mem(out_wanted, &out_cfg, &this->out_size_));

  if (this->in_buf_ == nullptr || this->out_buf_[0] == nullptr || this->out_buf_[1] == nullptr) {
    this->mark_failed(LOG_STR("Not enough PSRAM for the video buffers"));
    return;
  }

  if (xTaskCreatePinnedToCore(task_main_, "sd_video", TASK_STACK, this, 3, &this->task_, tskNO_AFFINITY) != pdPASS) {
    this->mark_failed(LOG_STR("Could not start the video task"));
    return;
  }
  this->disable_loop();
}

void SdVideo::dump_config() {
  ESP_LOGCONFIG(TAG,
                "SD video:\n"
                "  Base path: %s\n"
                "  FPS: %u\n"
                "  Max size: %ux%u\n"
                "  Max frame size: %u bytes\n"
                "  RGB order: %s",
                this->base_path_, this->fps_, this->max_width_, this->max_height_, (unsigned) this->in_size_,
                this->rgb_order_rgb_ ? LOG_STR_LITERAL("RGB") : LOG_STR_LITERAL("BGR"));
}

void SdVideo::play(const std::string &file, bool repeat) {
  if (this->is_failed())
    return;
  if (file.empty() || this->base_path_ == nullptr)
    return;
  if (strlen(this->base_path_) + file.size() + 2 > PATH_MAX_LEN) {
    ESP_LOGW(TAG, "Path too long: %s", file.c_str());
    return;
  }
  // The task reads path_ and repeat_ only when it is idle, so a running video is stopped first.
  this->pending_file_ = file;
  this->pending_repeat_ = repeat;
  this->has_pending_ = true;
  if (this->task_busy_.load())
    this->stop_request_.store(true);
  this->enable_loop();
}

void SdVideo::stop() {
  this->has_pending_ = false;
  if (this->task_busy_.load())
    this->stop_request_.store(true);
}

void SdVideo::loop() {
  const uint8_t frame = this->ready_frame_.load();
  if (frame != NO_FRAME) {
    const int64_t t0 = esp_timer_get_time();
    this->show_frame_(frame);
    this->show_us_ += (uint32_t) (esp_timer_get_time() - t0);
    this->ready_frame_.store(NO_FRAME);
    this->frames_shown_++;
  }

  if (this->finished_.exchange(false))
    this->finish_();

  if (this->has_pending_ && !this->task_busy_.load()) {
    this->has_pending_ = false;
    // "file:///sdcard/x.mjpeg" is an absolute path; anything else is relative to base_path
    static constexpr const char *FILE_PREFIX = "file://";
    const char *name = this->pending_file_.c_str();
    if (strncmp(name, FILE_PREFIX, strlen(FILE_PREFIX)) == 0) {
      snprintf(this->path_, sizeof(this->path_), "%s", name + strlen(FILE_PREFIX));
    } else {
      const char *sep = name[0] == '/' ? "" : "/";
      snprintf(this->path_, sizeof(this->path_), "%s%s%s", this->base_path_, sep, name);
    }
    this->repeat_ = this->pending_repeat_;
    this->stop_request_.store(false);
    this->frames_shown_ = 0;
    this->frames_skipped_ = 0;
    this->started_ms_ = millis();
    this->paused_.store(false);
    this->paused_ms_ = 0;
    this->read_us_ = 0;
    this->show_us_ = 0;
    this->decode_us_ = 0;
    if (!this->playing_) {
      this->playing_ = true;
      this->start_callback_.call();
    }
    ESP_LOGI(TAG, "Playing %s%s", this->path_, this->repeat_ ? LOG_STR_LITERAL(" (repeat)") : LOG_STR_LITERAL(""));
    this->task_busy_.store(true);
    xTaskNotifyGive(this->task_);
  }

  if (!this->playing_ && !this->has_pending_)
    this->disable_loop();
}

void SdVideo::finish_() {
  const uint32_t ms = millis() - this->started_ms_;
  const uint32_t frames = this->frames_shown_ > 0 ? this->frames_shown_ : 1;
  ESP_LOGI(TAG,
           "Video ended: %u frames in %u ms (%.1f fps), %u skipped; per frame: read %.1f ms, decode %.1f ms, "
           "show %.1f ms",
           (unsigned) this->frames_shown_, (unsigned) ms, this->get_fps(), (unsigned) this->frames_skipped_,
           this->read_us_ / 1000.0f / frames, this->decode_us_ / 1000.0f / frames,
           this->show_us_ / 1000.0f / frames);
  // Another video is waiting: keep the picture area visible and go straight on.
  if (this->has_pending_)
    return;
  this->playing_ = false;
  this->paused_.store(false);
  this->set_fullscreen(false);
  if (this->image_ != nullptr)
    lv_obj_add_flag(this->image_, LV_OBJ_FLAG_HIDDEN);
  this->end_callback_.call();
}

lv_obj_t *SdVideo::target_() const {
  if (this->fullscreen_ && this->fullscreen_container_ != nullptr && *this->fullscreen_container_ != nullptr)
    return *this->fullscreen_container_;
  if (this->container_ != nullptr)
    return *this->container_;
  return nullptr;
}

void SdVideo::set_fullscreen(bool fullscreen) {
  if (this->fullscreen_container_ == nullptr || *this->fullscreen_container_ == nullptr)
    return;
  if (fullscreen && !this->playing_)
    return;
  this->fullscreen_ = fullscreen;
  lv_obj_t *full = *this->fullscreen_container_;
  if (fullscreen) {
    lv_obj_remove_flag(full, LV_OBJ_FLAG_HIDDEN);
    lv_obj_move_foreground(full);
  } else {
    lv_obj_add_flag(full, LV_OBJ_FLAG_HIDDEN);
  }
  if (this->image_ != nullptr && this->target_() != nullptr) {
    lv_obj_set_parent(this->image_, this->target_());
    lv_obj_center(this->image_);
  }
}

void SdVideo::pause() {
  if (!this->playing_ || this->paused_.load())
    return;
  this->pause_start_ms_ = millis();
  this->paused_.store(true);
}

void SdVideo::resume() {
  if (!this->paused_.load())
    return;
  this->paused_ms_ += millis() - this->pause_start_ms_;
  this->paused_.store(false);
}

float SdVideo::get_fps() const {
  if (this->frames_shown_ == 0)
    return 0.0f;
  uint32_t ms = millis() - this->started_ms_ - this->paused_ms_;
  if (this->paused_.load())
    ms -= millis() - this->pause_start_ms_;
  return ms > 0 ? this->frames_shown_ * 1000.0f / ms : 0.0f;
}

void SdVideo::show_frame_(uint8_t index) {
  lv_obj_t *parent = this->target_();
  if (parent == nullptr)
    return;
  if (this->image_ == nullptr)
    this->image_ = lv_image_create(parent);
  lv_obj_remove_flag(this->image_, LV_OBJ_FLAG_HIDDEN);

  lv_image_dsc_t &dsc = this->dsc_[index];
  const bool size_changed = dsc.header.w != this->frame_width_[index] || dsc.header.h != this->frame_height_[index];
  dsc.header.magic = LV_IMAGE_HEADER_MAGIC;
  dsc.header.cf = LV_COLOR_FORMAT_RGB565;
  dsc.header.w = this->frame_width_[index];
  dsc.header.h = this->frame_height_[index];
  dsc.header.stride = this->frame_stride_[index];
  dsc.data_size = this->frame_stride_[index] * this->frame_height_[index];
  dsc.data = this->out_buf_[index];

  // Same descriptor, new pixels: LVGL must not use a cached copy
  lv_image_cache_drop(&dsc);
  if (size_changed)
    lv_image_header_cache_drop(&dsc);
  lv_image_set_src(this->image_, &dsc);
  if (size_changed)
    lv_obj_center(this->image_);
}

void SdVideo::task_main_(void *arg) {
  auto *self = static_cast<SdVideo *>(arg);
  for (;;) {
    ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
    self->run_file_();
    self->finished_.store(true);
    self->task_busy_.store(false);
    self->enable_loop_soon_any_context();
  }
}

bool SdVideo::decode_frame_(const uint8_t *data, size_t len, uint8_t target) {
  jpeg_decode_picture_info_t info{};
  if (jpeg_decoder_get_info(data, len, &info) != ESP_OK)
    return false;
  if (info.width > this->max_width_ || info.height > this->max_height_) {
    ESP_LOGW(TAG, "Frame %ux%u is larger than max %ux%u", (unsigned) info.width, (unsigned) info.height,
             this->max_width_, this->max_height_);
    return false;
  }
  jpeg_decode_cfg_t cfg{};
  cfg.output_format = JPEG_DECODE_OUT_FORMAT_RGB565;
  cfg.rgb_order = this->rgb_order_rgb_ ? JPEG_DEC_RGB_ELEMENT_ORDER_RGB : JPEG_DEC_RGB_ELEMENT_ORDER_BGR;
  cfg.conv_std = JPEG_YUV_RGB_CONV_STD_BT601;
  uint32_t out_len = 0;
  if (jpeg_decoder_process(this->decoder_, &cfg, data, len, this->out_buf_[target], this->out_size_, &out_len) !=
      ESP_OK)
    return false;
  // The decoder writes whole 16-pixel blocks, so a row is the width rounded up
  this->frame_width_[target] = info.width;
  this->frame_height_[target] = info.height;
  this->frame_stride_[target] = align16(info.width) * 2;
  return true;
}

void SdVideo::run_file_() {
  FILE *file = fopen(this->path_, "rb");
  if (file == nullptr) {
    ESP_LOGW(TAG, "Cannot open %s", this->path_);
    return;
  }
  uint8_t *buf = this->in_buf_;
  size_t len = 0;
  size_t scan = 2;
  bool eof = false;
  bool warned_size = false;
  uint8_t target = 0;
  // frame times in microseconds, so 24 fps really is 41.67 ms and not a rounded 41 ms
  const int64_t period_us = 1000000 / this->fps_;
  int64_t next_us = esp_timer_get_time();

  while (!this->stop_request_.load()) {
    // A frame starts with the JPEG start marker FF D8; drop anything before it
    if (len >= 2 && !(buf[0] == 0xFF && buf[1] == 0xD8)) {
      size_t start = 1;
      while (start + 1 < len && !(buf[start] == 0xFF && buf[start + 1] == 0xD8))
        start++;
      memmove(buf, buf + start, len - start);
      len -= start;
      scan = 2;
    }

    // ... and ends with FF D9 (inside the image data FF is always followed by 00)
    size_t end = 0;
    for (size_t i = scan; i + 1 < len; i++) {
      if (buf[i] == 0xFF && buf[i + 1] == 0xD9) {
        end = i + 2;
        break;
      }
    }

    if (end == 0) {
      scan = len > 3 ? len - 1 : 2;
      if (eof) {
        if (this->repeat_ && fseek(file, 0, SEEK_SET) == 0) {
          eof = false;
          len = 0;
          scan = 2;
          continue;
        }
        break;
      }
      if (len >= this->in_size_) {
        if (!warned_size) {
          ESP_LOGW(TAG, "A frame is larger than max_frame_size (%u bytes), skipped", (unsigned) this->in_size_);
          warned_size = true;
        }
        this->frames_skipped_++;
        len = 0;
        scan = 2;
      }
      const size_t want = std::min(this->in_size_ - len, READ_CHUNK);
      const int64_t t_read = esp_timer_get_time();
      const size_t got = fread(buf + len, 1, want, file);
      this->read_us_ += (uint32_t) (esp_timer_get_time() - t_read);
      if (got == 0)
        eof = true;
      len += got;
      continue;
    }

    // Wait until the main loop has shown the previous frame; then the other buffer is free
    while (this->ready_frame_.load() != NO_FRAME && !this->stop_request_.load())
      vTaskDelay(1);
    if (this->stop_request_.load())
      break;

    const int64_t t_decode = esp_timer_get_time();
    const bool decoded = this->decode_frame_(buf, end, target);
    this->decode_us_ += (uint32_t) (esp_timer_get_time() - t_decode);
    if (decoded) {
      this->ready_frame_.store(target);
      this->enable_loop_soon_any_context();
      target ^= 1;
    } else {
      this->frames_skipped_++;
    }
    memmove(buf, buf + end, len - end);
    len -= end;
    scan = 2;

    // hold while paused; afterwards continue at normal speed instead of catching up
    while (this->paused_.load() && !this->stop_request_.load())
      vTaskDelay(pdMS_TO_TICKS(20));
    next_us += period_us;
    const int64_t now_us = esp_timer_get_time();
    if (next_us > now_us) {
      vTaskDelay(pdMS_TO_TICKS((next_us - now_us) / 1000));
    } else if (now_us - next_us > period_us) {
      next_us = now_us;  // too slow or after a pause: do not rush the next frames
    }
  }
  fclose(file);
}

}  // namespace esphome::sd_video
