#pragma once

#include "esphome/core/defines.h"

#ifdef USE_ESP32

#include "esphome/components/audio/audio.h"
#include "esphome/components/media_source/media_source.h"
#include "esphome/core/component.h"
#include "esphome/core/helpers.h"

#include <micro_decoder/decoder_source.h>
#include <micro_decoder/types.h>

#include <atomic>
#include <memory>
#include <string>

#ifndef SD_AUDIO_MAX_FILES
#define SD_AUDIO_MAX_FILES 1
#endif

namespace esphome::sd_audio {

/// Media source for URIs "sd-audio://<id>". Each configured file is read once from the SD card into
/// PSRAM by a background task after boot, then played from there like an embedded audio_file.
class SdAudioMediaSource final : public Component,
                                 public media_source::MediaSource,
                                 public micro_decoder::DecoderListener {
 public:
  void setup() override;
  void loop() override;
  void dump_config() override;

  void add_file(const char *id, const char *path, micro_decoder::AudioFileType type);

  /// True once the file with this id has been read into memory.
  bool is_loaded(const std::string &id) const;

  // MediaSource interface
  bool play_uri(const std::string &uri) override;
  void handle_command(media_source::MediaSourceCommand command) override;
  bool can_handle(const std::string &uri) const override;

  // DecoderListener interface
  size_t on_audio_write(const uint8_t *data, size_t length, uint32_t timeout_ms) override;
  void on_stream_info(const micro_decoder::AudioStreamInfo &info) override;
  void on_state_change(micro_decoder::DecoderState state) override;

 protected:
  struct Entry {
    const char *id;
    const char *path;
    uint8_t *data;
    size_t length;
    micro_decoder::AudioFileType type;
    // Set by the loader task after data/length are written; read on the main loop.
    std::atomic<bool> loaded;
  };

  static void load_task_(void *arg);
  void load_files_();
  Entry *find_(const char *id);
  const Entry *find_(const char *id) const;

  std::unique_ptr<micro_decoder::DecoderSource> decoder_;
  audio::AudioStreamInfo stream_info_;
  Entry files_[SD_AUDIO_MAX_FILES];
  uint8_t num_files_{0};
  // Written from the main loop in handle_command(), read from the decoder task in on_audio_write().
  std::atomic<bool> pause_{false};
};

}  // namespace esphome::sd_audio

#endif  // USE_ESP32
