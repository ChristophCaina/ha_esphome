// Bluetooth-Brücke – Schritt 3: I²S → Bluetooth (A2DP), Kopplung merken, Steuerung per UART
//
// Board:      klassischer ESP32 (ESP32-WROOM), NICHT S2/S3/C3/ESP8266
// Bibliothek: "ESP32-A2DP" von Phil Schatzmann
// Arduino:    esp32-Paket von Espressif ab 3.x, Board "ESP32 Dev Module",
//             Partition Scheme "Huge APP (3MB No OTA/1MB SPIFFS)"
//
// Verkabelung (das ESPHome-Gerät gibt den I²S-Takt vor):
//   I²S BCLK (Takt)        → GPIO26
//   I²S LRCLK/WS           → GPIO25
//   I²S Daten              → GPIO22
//   UART: ESPHome TX       → GPIO16 (RX der Brücke)
//   UART: ESPHome RX       ← GPIO17 (TX der Brücke)
//   GND                    — GND
//
// Verhalten:
//   - Ein einmal gewähltes Gerät wird gespeichert. Nach dem Einschalten verbindet sich die Brücke
//     von selbst wieder damit, sobald es erreichbar ist (Kopplungsmodus ist dann nicht nötig).
//   - Ohne gespeichertes Gerät sucht sie laufend nach Audio-Geräten und meldet die Liste.
//   - "Vergessen" löscht das gespeicherte Gerät und startet die Suche neu.
//
// Befehle (UART 115200 Baud, eine Zeile je Befehl; dieselben gehen im seriellen Monitor):
//   WAEHLE <nr>   Gerät aus der Liste wählen und verbinden ("<nr>" allein geht im Monitor auch)
//   VERGESSEN     gespeichertes Gerät löschen, Verbindung trennen, neu suchen
//   LISTE         Liste und Status erneut senden ("l")
//   STATUS        Datenrate von I²S im Monitor zeigen ("s")
//   VOL <0-127>   Lautstärke im Kopfhörer (wird gespeichert und nach jedem Verbinden gesetzt)
//
// Meldungen an ESPHome (eine Zeile je Meldung):
//   ST:SUCHE | ST:VERBINDE | ST:VERBUNDEN | ST:GETRENNT     Verbindungszustand
//   GN:<name>                                               gespeichertes/verbundenes Gerät ("" = keins)
//   AU:<zustand>                                            Audio (Started, Stopped, Suspended ...)
//   LS / LG:<nr>|<signal dBm>|<name> / LE                    Geräteliste (Anfang, Eintrag, Ende)
//   VO:<0-127>                                              Lautstärke im Kopfhörer (auch nach Tasten am Headset)

#include <Preferences.h>
#include "BluetoothA2DPSource.h"
#include "driver/i2s_std.h"

static constexpr gpio_num_t PIN_BCLK = GPIO_NUM_26;
static constexpr gpio_num_t PIN_WS = GPIO_NUM_25;
static constexpr gpio_num_t PIN_DATA = GPIO_NUM_22;
static constexpr int PIN_UART_RX = 16;
static constexpr int PIN_UART_TX = 17;
static constexpr uint32_t ABTASTRATE = 44100;
static constexpr int MAX_GERAETE = 20;
static constexpr uint32_t STATUS_INTERVALL_MS = 5000;

struct Geraet {
  char name[48];
  esp_bd_addr_t adresse;
  int rssi;
};

enum class Zustand : uint8_t { SUCHE, VERBINDE, VERBUNDEN, GETRENNT };

BluetoothA2DPSource a2dp;
Preferences speicher;
// Ton unverändert weitergeben; geregelt wird im Kopfhörer selbst (AVRCP), das klingt besser
A2DPNoVolumeControl ohne_daempfung;
static i2s_chan_handle_t i2s_rx = nullptr;
static Geraet geraete[MAX_GERAETE];
static volatile int anzahl = 0;
static volatile int auswahl = -1;
static volatile bool liste_senden = false;
static volatile bool status_senden = true;
static volatile Zustand zustand = Zustand::SUCHE;
static volatile uint32_t bytes_gelesen = 0;
static volatile uint32_t aussetzer = 0;
static char geraet_name[48] = "";       // gespeichertes bzw. verbundenes Gerät
static char audio_zustand[16] = "";
static volatile bool name_speichern = false;
static volatile bool neustart = false;
static uint8_t lautstaerke = 100;           // 0–127, gespeichert unter "vol"
static uint32_t lautstaerke_senden_ab = 0;  // millis(), 0 = nichts zu senden
static int gemeldete_lautstaerke = -1;

static const char *zustand_text(Zustand z) {
  switch (z) {
    case Zustand::SUCHE: return "SUCHE";
    case Zustand::VERBINDE: return "VERBINDE";
    case Zustand::VERBUNDEN: return "VERBUNDEN";
    default: return "GETRENNT";
  }
}

// Meldung an ESPHome (UART) und in den seriellen Monitor
static void melden(const char *zeile) {
  Serial2.println(zeile);
  Serial.println(zeile);
}

// ---- I²S als Empfänger (Slave) ----------------------------------------------------------------
static void i2s_starten() {
  i2s_chan_config_t kanal = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_SLAVE);
  kanal.dma_desc_num = 8;
  kanal.dma_frame_num = 512;
  ESP_ERROR_CHECK(i2s_new_channel(&kanal, nullptr, &i2s_rx));
  i2s_std_config_t std = {
      .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(ABTASTRATE),
      .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO),
      .gpio_cfg =
          {
              .mclk = I2S_GPIO_UNUSED,
              .bclk = PIN_BCLK,
              .ws = PIN_WS,
              .dout = I2S_GPIO_UNUSED,
              .din = PIN_DATA,
              .invert_flags = {.mclk_inv = false, .bclk_inv = false, .ws_inv = false},
          },
  };
  ESP_ERROR_CHECK(i2s_channel_init_std_mode(i2s_rx, &std));
  ESP_ERROR_CHECK(i2s_channel_enable(i2s_rx));
}

int32_t von_i2s(Frame *frames, int32_t frame_count) {
  const size_t gewollt = frame_count * sizeof(Frame);
  size_t gelesen = 0;
  i2s_channel_read(i2s_rx, frames, gewollt, &gelesen, pdMS_TO_TICKS(5));
  if (gelesen < gewollt) {
    memset(reinterpret_cast<uint8_t *>(frames) + gelesen, 0, gewollt - gelesen);
    if (gelesen > 0)
      aussetzer++;
  }
  bytes_gelesen += gelesen;
  return frame_count;
}

// ---- Bluetooth-Rückrufe (laufen im Bluetooth-Task: nur Merker setzen) ---------------------------
static int finde(const esp_bd_addr_t adresse) {
  for (int i = 0; i < anzahl; i++)
    if (memcmp(geraete[i].adresse, adresse, ESP_BD_ADDR_LEN) == 0)
      return i;
  return -1;
}

bool geraet_gefunden(const char *name, esp_bd_addr_t adresse, int rssi) {
  int i = finde(adresse);
  if (i < 0 && anzahl < MAX_GERAETE) {
    i = anzahl;
    memcpy(geraete[i].adresse, adresse, ESP_BD_ADDR_LEN);
    anzahl = i + 1;
  }
  if (i < 0)
    return false;
  strlcpy(geraete[i].name, (name && name[0]) ? name : "(ohne Namen)", sizeof(geraete[i].name));
  for (char *c = geraete[i].name; *c; c++)
    if (*c == '|' || *c == '\n' || *c == '\r')
      *c = ' ';
  geraete[i].rssi = rssi;
  if (i == auswahl) {
    strlcpy(geraet_name, geraete[i].name, sizeof(geraet_name));
    zustand = Zustand::VERBINDE;
    status_senden = true;
    return true;  // Bibliothek verbindet und merkt sich die Adresse (NVS)
  }
  return false;
}

void suche_geaendert(esp_bt_gap_discovery_state_t s) {
  if (s == ESP_BT_GAP_DISCOVERY_STOPPED && zustand == Zustand::SUCHE)
    liste_senden = true;
}

void verbindung_geaendert(esp_a2d_connection_state_t s, void *) {
  switch (s) {
    case ESP_A2D_CONNECTION_STATE_CONNECTED:
      zustand = Zustand::VERBUNDEN;
      name_speichern = true;
      // Kurz warten, bis der Kopfhörer seine Fernbedienung (AVRCP) angemeldet hat
      lautstaerke_senden_ab = millis() + 1500;
      break;
    case ESP_A2D_CONNECTION_STATE_CONNECTING:
      zustand = Zustand::VERBINDE;
      break;
    case ESP_A2D_CONNECTION_STATE_DISCONNECTED:
      zustand = geraet_name[0] ? Zustand::GETRENNT : Zustand::SUCHE;
      break;
    default:
      break;
  }
  status_senden = true;
}

void audio_geaendert(esp_a2d_audio_state_t s, void *) {
  strlcpy(audio_zustand, a2dp.to_str(s), sizeof(audio_zustand));
  status_senden = true;
}

// ---- Meldungen ---------------------------------------------------------------------------------
static void status_ausgeben() {
  char zeile[80];
  snprintf(zeile, sizeof(zeile), "ST:%s", zustand_text(zustand));
  melden(zeile);
  snprintf(zeile, sizeof(zeile), "GN:%s", geraet_name);
  melden(zeile);
  if (audio_zustand[0]) {
    snprintf(zeile, sizeof(zeile), "AU:%s", audio_zustand);
    melden(zeile);
  }
}

static void liste_ausgeben() {
  char zeile[80];
  melden("LS");
  for (int i = 0; i < anzahl; i++) {
    snprintf(zeile, sizeof(zeile), "LG:%d|%d|%s", i + 1, geraete[i].rssi, geraete[i].name);
    melden(zeile);
  }
  melden("LE");
}

// ---- Befehle -----------------------------------------------------------------------------------
static void lautstaerke_setzen(int v) {
  lautstaerke = constrain(v, 0, 127);
  speicher.putUChar("vol", lautstaerke);
  if (zustand == Zustand::VERBUNDEN)
    lautstaerke_senden_ab = millis();
}

static void vergessen() {
  melden("ST:SUCHE");
  melden("GN:");
  speicher.remove("name");
  a2dp.disconnect();
  a2dp.clean_last_connection();
  neustart = true;  // sauberer Neubeginn der Suche
}

static void waehlen(int nr) {
  if (nr < 1 || nr > anzahl) {
    Serial.printf("Ungültige Nummer %d\n", nr);
    return;
  }
  if (zustand == Zustand::VERBUNDEN || zustand == Zustand::GETRENNT) {
    // Erst das alte Gerät lösen, dann das neue nach dem Neustart in der Suche verbinden
    speicher.putBytes("neu", geraete[nr - 1].adresse, ESP_BD_ADDR_LEN);
    vergessen();
    return;
  }
  auswahl = nr - 1;
  Serial.printf("Gewählt: %s – verbinde bei der nächsten Suchrunde ...\n", geraete[nr - 1].name);
}

static void befehl(String zeile) {
  zeile.trim();
  if (zeile.isEmpty())
    return;
  String gross = zeile;
  gross.toUpperCase();
  if (gross.startsWith("WAEHLE "))
    waehlen(zeile.substring(7).toInt());
  else if (gross == "VERGESSEN")
    vergessen();
  else if (gross == "LISTE" || gross == "L") {
    status_ausgeben();
    liste_ausgeben();
  } else if (gross.startsWith("VOL ")) {
    lautstaerke_setzen(zeile.substring(4).toInt());
  } else if (gross == "STATUS" || gross == "S") {
    static uint32_t letzte_bytes = 0, letzte_zeit = 0;
    const uint32_t jetzt = millis(), b = bytes_gelesen;
    const float sek = (jetzt - letzte_zeit) / 1000.0f;
    Serial.printf("I²S: %.0f Byte/s (erwartet %u bei Musik), Aussetzer: %u\n",
                  letzte_zeit ? (b - letzte_bytes) / sek : 0.0f, (unsigned) (ABTASTRATE * 4), (unsigned) aussetzer);
    letzte_bytes = b;
    letzte_zeit = jetzt;
  } else if (isDigit(zeile[0]))
    waehlen(zeile.toInt());
  else
    Serial.printf("Unbekannter Befehl: %s\n", zeile.c_str());
}

static void eingaben_lesen(Stream &s, String &puffer) {
  while (s.available()) {
    const char c = s.read();
    if (c == '\n' || c == '\r') {
      befehl(puffer);
      puffer = "";
    } else if (puffer.length() < 64) {
      puffer += c;
    }
  }
}

void setup() {
  Serial.begin(115200);
  Serial2.begin(115200, SERIAL_8N1, PIN_UART_RX, PIN_UART_TX);
  speicher.begin("bt_bruecke", false);
  speicher.getString("name", geraet_name, sizeof(geraet_name));
  lautstaerke = speicher.getUChar("vol", lautstaerke);
  i2s_starten();

  // Nach "anderes Gerät wählen": dieses in der Suche sofort verbinden
  esp_bd_addr_t neu;
  if (speicher.getBytes("neu", neu, ESP_BD_ADDR_LEN) == ESP_BD_ADDR_LEN) {
    speicher.remove("neu");
    memcpy(geraete[0].adresse, neu, ESP_BD_ADDR_LEN);
    strlcpy(geraete[0].name, "(gewählt)", sizeof(geraete[0].name));
    anzahl = 1;
    auswahl = 0;
  }

  zustand = geraet_name[0] ? Zustand::VERBINDE : Zustand::SUCHE;
  // Sehr viele Versuche: das gespeicherte Gerät wird verbunden, sobald es eingeschaltet wird
  a2dp.set_auto_reconnect(true, 100000);
  a2dp.set_ssid_callback(geraet_gefunden);
  a2dp.set_discovery_mode_callback(suche_geaendert);
  a2dp.set_on_connection_state_changed(verbindung_geaendert);
  a2dp.set_on_audio_state_changed(audio_geaendert);
  a2dp.set_data_callback_in_frames(von_i2s);
  a2dp.set_volume_control(&ohne_daempfung);
  a2dp.start();
  melden(geraet_name[0] ? "ST:VERBINDE" : "ST:SUCHE");
}

void loop() {
  static String puffer_usb, puffer_uart;
  static uint32_t letzter_status = 0;
  eingaben_lesen(Serial, puffer_usb);
  eingaben_lesen(Serial2, puffer_uart);

  if (name_speichern) {
    name_speichern = false;
    if (!geraet_name[0] && auswahl >= 0)
      strlcpy(geraet_name, geraete[auswahl].name, sizeof(geraet_name));
    speicher.putString("name", geraet_name);
  }
  if (liste_senden) {
    liste_senden = false;
    liste_ausgeben();
  }
  const uint32_t jetzt = millis();
  if (status_senden || jetzt - letzter_status > STATUS_INTERVALL_MS) {
    status_senden = false;
    letzter_status = jetzt;
    status_ausgeben();
  }
  // Gespeicherte Lautstärke an den Kopfhörer schicken (nach dem Verbinden oder nach VOL)
  if (lautstaerke_senden_ab && (int32_t) (jetzt - lautstaerke_senden_ab) >= 0) {
    lautstaerke_senden_ab = 0;
    esp_avrc_ct_send_set_absolute_volume_cmd(0, lautstaerke);
    a2dp.set_volume(lautstaerke);
  }
  // Lautstärke melden, auch wenn sie am Headset per Taste geändert wurde
  if (zustand == Zustand::VERBUNDEN && a2dp.get_volume() != gemeldete_lautstaerke &&
      lautstaerke_senden_ab == 0) {
    gemeldete_lautstaerke = a2dp.get_volume();
    if (gemeldete_lautstaerke != lautstaerke) {  // am Headset geändert: fürs nächste Verbinden merken
      lautstaerke = gemeldete_lautstaerke;
      speicher.putUChar("vol", lautstaerke);
    }
    char zeile[12];
    snprintf(zeile, sizeof(zeile), "VO:%d", gemeldete_lautstaerke);
    melden(zeile);
  }
  if (neustart) {
    delay(300);
    ESP.restart();
  }
  delay(20);
}
