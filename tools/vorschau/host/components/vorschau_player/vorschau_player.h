#pragma once
#include "esphome/core/component.h"
#include "esphome/components/media_player/media_player.h"

namespace esphome::vorschau_player {

// Media Player ohne Ton: Zustand und Lautstärke setzt die Vorschau-Konfiguration per Lambda.
class VorschauPlayer final : public media_player::MediaPlayer, public Component {
 public:
  media_player::MediaPlayerTraits get_traits() override { return {}; }
  void control(const media_player::MediaPlayerCall &call) override {}
};

}  // namespace esphome::vorschau_player
