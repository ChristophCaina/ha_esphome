#include "sd_video.h"

#include "esphome/core/application.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"

// Image cache functions are only in the private API of LVGL 9
#include <lvgl_private.h>

#include <cstdio>
#include <cstring>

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
    this->show_frame_(frame);
    this->ready_frame_.store(NO_FRAME);
    this->frames_shown_++;
  }

  if (this->finished_.exchange(false))
    this->finish_();

  if (this->has_pending_ && !this->task_busy_.load()) {
    this->has_pending_ = false;
    const char *sep = (!this->pending_file_.empty() && this->pending_file_[0] == '/') ? "" : "/";
    snprintf(this->path_, sizeof(this->path_), "%s%s%s", this->base_path_, sep, this->pending_file_.c_str());
    this->repeat_ = this->pending_repeat_;
    this->stop_request_.store(false);
    this->frames_shown_ = 0;
    this->frames_skipped_ = 0;
    this->started_ms_ = millis();
    if (!this->playing_) {
      this->playing_ = true;
      if (this->container_ != nullptr && *this->container_ != nullptr) {
        lv_obj_remove_flag(*this->container_, LV_OBJ_FLAG_HIDDEN);
        lv_obj_move_foreground(*this->container_);
      }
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
  ESP_LOGI(TAG, "Video ended: %u frames in %u ms (%.1f fps), %u skipped", (unsigned) this->frames_shown_,
           (unsigned) ms, ms > 0 ? this->frames_shown_ * 1000.0f / ms : 0.0f, (unsigned) this->frames_skipped_);
  // Another video is waiting: keep the picture area visible and go straight on.
  if (this->has_pending_)
    return;
  this->playing_ = false;
  if (this->container_ != nullptr && *this->container_ != nullptr)
    lv_obj_add_flag(*this->container_, LV_OBJ_FLAG_HIDDEN);
  this->end_callback_.call();
}

void SdVideo::show_frame_(uint8_t index) {
  if (this->container_ == nullptr || *this->container_ == nullptr)
    return;
  if (this->image_ == nullptr)
    this->image_ = lv_image_create(*this->container_);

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
  const TickType_t period = pdMS_TO_TICKS(1000 / this->fps_);
  TickType_t last_wake = xTaskGetTickCount();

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
      const size_t got = fread(buf + len, 1, want, file);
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

    if (this->decode_frame_(buf, end, target)) {
      this->ready_frame_.store(target);
      this->enable_loop_soon_any_context();
      target ^= 1;
    } else {
      this->frames_skipped_++;
    }
    memmove(buf, buf + end, len - end);
    len -= end;
    scan = 2;
    vTaskDelayUntil(&last_wake, period);
  }
  fclose(file);
}

}  // namespace esphome::sd_video
