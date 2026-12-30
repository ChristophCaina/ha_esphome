#pragma once
// Platzhalter für die Konsolen-Vorschau auf der Plattform host (#93)
#include <cstdint>
#include <string>
#include <vector>

namespace esphome::vorschau {

// wie voice_assistant::Timer (die Oberfläche liest nur diese Felder)
struct Timer {
  std::string id;
  std::string name;
  uint32_t total_seconds;
  uint32_t seconds_left;
  bool is_active;
};

inline std::vector<Timer> &timers() {
  static std::vector<Timer> liste;
  return liste;
}

// per HA-Aktion gestellte Timer (globals lokale_timer in timer.yaml)
inline std::vector<Timer> &lokale_timer() {
  static std::vector<Timer> liste;
  return liste;
}

}  // namespace esphome::vorschau
