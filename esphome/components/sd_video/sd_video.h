#pragma once

#include "esphome/core/automation.h"
#include "esphome/core/component.h"
#include "esphome/core/helpers.h"

#include <lvgl.h>
#include <algorithm>
#include <atomic>
#include <string>

#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include "driver/jpeg_decode.h"

namespace esphome::sd_video {

/// Plays an MJPEG file (JPEG frames one after another, e.g. `ffmpeg -f mjpeg`) from the SD card.
/// A background task reads and decodes the frames with the P4 hardware decoder into two PSRAM
/// buffers; the main loop shows the finished buffer in an LVGL image inside `container`.
class SdVideo final : public Component {
 public:
  void set_container(lv_obj_t **container) { this->container_ = container; }
  /// Optional full-screen object (hidden until set_fullscreen(true)); the picture moves into it.
  void set_fullscreen_container(lv_obj_t **container) { this->fullscreen_container_ = container; }
  void set_base_path(const char *base_path) { this->base_path_ = base_path; }
  void set_fps(uint8_t fps) { this->fps_ = fps; }
  void set_max_size(uint16_t width, uint16_t height) {
    this->max_width_ = width;
    this->max_height_ = height;
  }
  void set_max_frame_size(uint32_t size) { this->max_frame_size_ = size; }
  void set_rgb_order_rgb(bool rgb) { this->rgb_order_rgb_ = rgb; }

  void setup() override;
  void loop() override;
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::LATE; }

  /// Start a file, relative to the base path ("/video/test.mjpeg"). A running video is stopped first.
  void play(const std::string &file, bool repeat);
  void stop();
  bool is_playing() const { return this->playing_; }
  void pause();
  void resume();
  void toggle_pause() { this->paused_.load() ? this->resume() : this->pause(); }
  bool is_paused() const { return this->playing_ && this->paused_.load(); }
  void set_fullscreen(bool fullscreen);
  bool is_fullscreen() const { return this->fullscreen_; }
  /// Path of the current (or last) video
  const char *get_file() const { return this->path_; }
  /// Frames shown per second since the start (0 when stopped)
  float get_fps() const;

  template<typename F> void add_on_start_callback(F &&callback) { this->start_callback_.add(std::forward<F>(callback)); }
  template<typename F> void add_on_end_callback(F &&callback) { this->end_callback_.add(std::forward<F>(callback)); }

 protected:
  static constexpr uint8_t NO_FRAME = 0xFF;
  static constexpr size_t PATH_MAX_LEN = 160;

  static void task_main_(void *arg);
  void run_file_();
  bool decode_frame_(const uint8_t *data, size_t len, uint8_t target);
  void show_frame_(uint8_t index);
  void finish_();
  lv_obj_t *target_() const;

  lv_obj_t **container_{nullptr};
  lv_obj_t **fullscreen_container_{nullptr};
  lv_obj_t *image_{nullptr};
  const char *base_path_{"/sdcard"};

  jpeg_decoder_handle_t decoder_{nullptr};
  TaskHandle_t task_{nullptr};
  uint8_t *in_buf_{nullptr};
  uint8_t *out_buf_[2]{nullptr, nullptr};
  lv_image_dsc_t dsc_[2]{};
  size_t in_size_{0};
  size_t out_size_{0};
  uint32_t max_frame_size_{256 * 1024};

  CallbackManager<void()> start_callback_;
  CallbackManager<void()> end_callback_;

  // shared with the task
  std::atomic<uint8_t> ready_frame_{NO_FRAME};
  std::atomic<bool> stop_request_{false};
  std::atomic<bool> task_busy_{false};
  std::atomic<bool> finished_{false};
  std::atomic<bool> paused_{false};
  // time spent per step, for the log at the end (written by the task)
  uint32_t read_us_{0};
  uint32_t decode_us_{0};
  uint32_t show_us_{0};
  uint32_t paused_ms_{0};
  uint32_t pause_start_ms_{0};
  uint16_t frame_width_[2]{0, 0};
  uint16_t frame_height_[2]{0, 0};
  uint16_t frame_stride_[2]{0, 0};
  uint32_t frames_shown_{0};
  uint32_t frames_skipped_{0};
  uint32_t started_ms_{0};
  char path_[PATH_MAX_LEN]{};
  std::string pending_file_;

  uint16_t max_width_{1024};
  uint16_t max_height_{600};
  uint8_t fps_{15};
  bool rgb_order_rgb_{false};
  bool repeat_{false};
  bool playing_{false};
  bool fullscreen_{false};
  bool has_pending_{false};
  bool pending_repeat_{false};
};

template<typename... Ts> class PlayAction : public Action<Ts...>, public Parented<SdVideo> {
 public:
  TEMPLATABLE_VALUE(std::string, file)
  TEMPLATABLE_VALUE(bool, repeat)

  void play(const Ts &...x) override { this->parent_->play(this->file_.value(x...), this->repeat_.value(x...)); }
};

template<typename... Ts> class StopAction : public Action<Ts...>, public Parented<SdVideo> {
 public:
  void play(const Ts &...x) override { this->parent_->stop(); }
};

template<typename... Ts> class IsPlayingCondition : public Condition<Ts...>, public Parented<SdVideo> {
 public:
  bool check(const Ts &...x) override { return this->parent_->is_playing(); }
};

}  // namespace esphome::sd_video
