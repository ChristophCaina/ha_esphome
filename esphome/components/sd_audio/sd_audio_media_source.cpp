#include "sd_audio_media_source.h"

#ifdef USE_ESP32

#include "esphome/core/hal.h"
#include "esphome/core/log.h"

#include <esp_heap_caps.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <sys/stat.h>

#include <algorithm>
#include <cstdio>
#include <cstring>

namespace esphome::sd_audio {

ESPHOME_LOG_TAG(TAG, "sd_audio");

static constexpr uint32_t AUDIO_WRITE_TIMEOUT_MS = 50;
static constexpr size_t DECODER_TASK_STACK_SIZE = 5120;
static constexpr uint8_t DECODER_TASK_PRIORITY = 2;
static constexpr uint32_t PAUSE_POLL_DELAY_MS = 20;
static constexpr size_t LOAD_TASK_STACK_SIZE = 4096;
static constexpr uint8_t LOAD_TASK_PRIORITY = 1;
// The SD card is mounted by another component during boot; wait this long for it.
static constexpr uint32_t MOUNT_WAIT_MS = 30000;
static constexpr uint32_t MOUNT_POLL_MS = 500;
static constexpr size_t READ_CHUNK = 32 * 1024;
static constexpr char URI_PREFIX[] = "sd-audio://";

void SdAudioMediaSource::add_file(const char *id, const char *path, micro_decoder::AudioFileType type) {
  Entry &e = this->files_[this->num_files_++];
  e.id = id;
  e.path = path;
  e.data = nullptr;
  e.length = 0;
  e.type = type;
  e.loaded.store(false);
}

void SdAudioMediaSource::dump_config() {
  ESP_LOGCONFIG(TAG, "SD Audio Media Source:");
  for (uint8_t i = 0; i < this->num_files_; i++) {
    const Entry &e = this->files_[i];
    ESP_LOGCONFIG(TAG, "  %s: %s (%s)", e.id, e.path,
                  e.loaded.load() ? LOG_STR_LITERAL("loaded") : LOG_STR_LITERAL("not loaded"));
  }
}

void SdAudioMediaSource::setup() {
  this->disable_loop();

  micro_decoder::DecoderConfig config;
  config.audio_write_timeout_ms = AUDIO_WRITE_TIMEOUT_MS;
  config.decoder_priority = DECODER_TASK_PRIORITY;
  config.decoder_stack_size = DECODER_TASK_STACK_SIZE;
  this->decoder_ = std::make_unique<micro_decoder::DecoderSource>(config);
  this->decoder_->set_listener(this);

  if (xTaskCreate(SdAudioMediaSource::load_task_, "sd_audio_load", LOAD_TASK_STACK_SIZE, this, LOAD_TASK_PRIORITY,
                  nullptr) != pdPASS) {
    this->mark_failed(LOG_STR("Could not start loader task"));
  }
}

void SdAudioMediaSource::load_task_(void *arg) {
  static_cast<SdAudioMediaSource *>(arg)->load_files_();
  vTaskDelete(nullptr);
}

// Runs on the loader task. Only writes Entry::data/length before publishing them with `loaded`.
void SdAudioMediaSource::load_files_() {
  for (uint8_t i = 0; i < this->num_files_; i++) {
    Entry &e = this->files_[i];
    struct stat st {};
    uint32_t waited = 0;
    while (stat(e.path, &st) != 0 && waited < MOUNT_WAIT_MS) {
      vTaskDelay(pdMS_TO_TICKS(MOUNT_POLL_MS));
      waited += MOUNT_POLL_MS;
    }
    if (waited >= MOUNT_WAIT_MS || st.st_size <= 0) {
      ESP_LOGW(TAG, "'%s' not found: %s", e.id, e.path);
      continue;
    }
    const size_t size = st.st_size;
    auto *buf = static_cast<uint8_t *>(heap_caps_malloc(size, MALLOC_CAP_SPIRAM));
    if (buf == nullptr) {
      ESP_LOGE(TAG, "'%s': no memory for %u bytes", e.id, (unsigned) size);
      continue;
    }
    FILE *f = fopen(e.path, "rb");
    if (f == nullptr) {
      ESP_LOGW(TAG, "'%s': cannot open %s", e.id, e.path);
      heap_caps_free(buf);
      continue;
    }
    const uint32_t start = millis();
    size_t done = 0;
    while (done < size) {
      const size_t n = fread(buf + done, 1, std::min(READ_CHUNK, size - done), f);
      if (n == 0)
        break;
      done += n;
    }
    fclose(f);
    if (done != size) {
      ESP_LOGW(TAG, "'%s': read %u of %u bytes", e.id, (unsigned) done, (unsigned) size);
      heap_caps_free(buf);
      continue;
    }
    e.data = buf;
    e.length = size;
    e.loaded.store(true, std::memory_order_release);
    ESP_LOGI(TAG, "'%s' loaded: %u bytes in %u ms", e.id, (unsigned) size, (unsigned) (millis() - start));
  }
}

SdAudioMediaSource::Entry *SdAudioMediaSource::find_(const char *id) {
  for (uint8_t i = 0; i < this->num_files_; i++) {
    if (strcmp(this->files_[i].id, id) == 0)
      return &this->files_[i];
  }
  return nullptr;
}

const SdAudioMediaSource::Entry *SdAudioMediaSource::find_(const char *id) const {
  return const_cast<SdAudioMediaSource *>(this)->find_(id);
}

bool SdAudioMediaSource::is_loaded(const std::string &id) const {
  const Entry *e = this->find_(id.c_str());
  return e != nullptr && e->loaded.load(std::memory_order_acquire);
}

void SdAudioMediaSource::loop() { this->decoder_->loop(); }

bool SdAudioMediaSource::can_handle(const std::string &uri) const { return uri.starts_with(URI_PREFIX); }

// Called from the orchestrator on the main loop.
bool SdAudioMediaSource::play_uri(const std::string &uri) {
  if (!this->is_ready() || this->is_failed() || !this->has_listener())
    return false;
  if (this->get_state() != media_source::MediaSourceState::IDLE) {
    ESP_LOGE(TAG, "Cannot play '%s': source is busy", uri.c_str());
    return false;
  }
  if (!uri.starts_with(URI_PREFIX)) {
    ESP_LOGE(TAG, "Invalid URI: '%s'", uri.c_str());
    return false;
  }
  const char *id = uri.c_str() + sizeof(URI_PREFIX) - 1;
  const Entry *e = this->find_(id);
  if (e == nullptr) {
    ESP_LOGE(TAG, "Unknown file: '%s'", id);
    return false;
  }
  if (!e->loaded.load(std::memory_order_acquire)) {
    ESP_LOGW(TAG, "'%s' is not loaded from the SD card (yet)", id);
    return false;
  }
  if (!this->decoder_->play_buffer(e->data, e->length, e->type)) {
    ESP_LOGE(TAG, "Failed to start playback of '%s'", id);
    return false;
  }
  this->pause_.store(false, std::memory_order_relaxed);
  this->enable_loop();
  return true;
}

// Called from the orchestrator on the main loop. Same behaviour as audio_file.
void SdAudioMediaSource::handle_command(media_source::MediaSourceCommand command) {
  switch (command) {
    case media_source::MediaSourceCommand::STOP:
      this->decoder_->stop();
      break;
    case media_source::MediaSourceCommand::PAUSE:
      if (this->get_state() != media_source::MediaSourceState::PLAYING)
        break;
      this->set_state_(media_source::MediaSourceState::PAUSED);
      this->pause_.store(true, std::memory_order_relaxed);
      break;
    case media_source::MediaSourceCommand::PLAY:
      if (this->get_state() != media_source::MediaSourceState::PAUSED)
        break;
      this->set_state_(media_source::MediaSourceState::PLAYING);
      this->pause_.store(false, std::memory_order_relaxed);
      break;
    default:
      break;
  }
}

// Called from the decoder task.
size_t SdAudioMediaSource::on_audio_write(const uint8_t *data, size_t length, uint32_t timeout_ms) {
  if (this->pause_.load(std::memory_order_relaxed)) {
    vTaskDelay(pdMS_TO_TICKS(PAUSE_POLL_DELAY_MS));
    return 0;
  }
  return this->write_output(data, length, timeout_ms, this->stream_info_);
}

// Called from the decoder task before the first on_audio_write().
void SdAudioMediaSource::on_stream_info(const micro_decoder::AudioStreamInfo &info) {
  this->stream_info_ = audio::AudioStreamInfo(info.get_bits_per_sample(), info.get_channels(), info.get_sample_rate());
}

// Runs inside decoder_->loop() on the main loop.
void SdAudioMediaSource::on_state_change(micro_decoder::DecoderState state) {
  switch (state) {
    case micro_decoder::DecoderState::IDLE:
      this->set_state_(media_source::MediaSourceState::IDLE);
      this->disable_loop();
      break;
    case micro_decoder::DecoderState::PLAYING:
      this->set_state_(media_source::MediaSourceState::PLAYING);
      break;
    case micro_decoder::DecoderState::FAILED:
      this->set_state_(media_source::MediaSourceState::ERROR);
      break;
    default:
      break;
  }
}

}  // namespace esphome::sd_audio

#endif  // USE_ESP32
