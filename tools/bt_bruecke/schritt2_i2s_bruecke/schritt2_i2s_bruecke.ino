// Bluetooth-Brücke – Schritt 2: Ton per I²S annehmen und per Bluetooth (A2DP) ans Headset schicken
//
// Board:      klassischer ESP32 (ESP32-WROOM), NICHT S2/S3/C3/ESP8266
// Bibliothek: "ESP32-A2DP" von Phil Schatzmann
// Arduino:    esp32-Paket von Espressif ab Version 3.x (ESP-IDF 5),
//             Board "ESP32 Dev Module", Partition Scheme "Huge APP (3MB No OTA/1MB SPIFFS)"
//
// Verkabelung (die Quelle, z. B. Box3 oder CrowPanel, gibt den Takt vor; die Brücke hört nur zu):
//   Quelle BCLK (Takt)      → GPIO26
//   Quelle LRCLK/WS         → GPIO25
//   Quelle DOUT (Daten)     → GPIO22
//   Quelle GND              → GND
// Format: 44,1 kHz, 16 Bit, Stereo, Philips-I²S (ESPHome-Standard).
//
// Bedienung im seriellen Monitor (115200 Baud, Zeilenende "Neue Zeile"):
//   Nummer + Enter  = Gerät aus der Liste wählen
//   l               = Liste zeigen
//   s               = Status (Bytes pro Sekunde von I²S, Aussetzer)

#include "BluetoothA2DPSource.h"
#include "driver/i2s_std.h"

static constexpr gpio_num_t PIN_BCLK = GPIO_NUM_26;
static constexpr gpio_num_t PIN_WS = GPIO_NUM_25;
static constexpr gpio_num_t PIN_DATA = GPIO_NUM_22;
static constexpr uint32_t ABTASTRATE = 44100;
static constexpr int MAX_GERAETE = 20;

struct Geraet {
  char name[64];
  esp_bd_addr_t adresse;
  int rssi;
};

BluetoothA2DPSource a2dp;
static i2s_chan_handle_t i2s_rx = nullptr;
static Geraet geraete[MAX_GERAETE];
static volatile int anzahl = 0;
static volatile int auswahl = -1;
static volatile bool liste_zeigen = false;
static volatile bool verbunden = false;
static volatile uint32_t bytes_gelesen = 0;  // für den Status
static volatile uint32_t aussetzer = 0;      // Anfragen, bei denen I²S zu wenig lieferte

// ---- I²S als Empfänger (Slave): Takt kommt von der Quelle --------------------------------------
static void i2s_starten() {
  i2s_chan_config_t kanal = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_SLAVE);
  kanal.dma_desc_num = 8;
  kanal.dma_frame_num = 512;  // ca. 90 ms Puffer gegen kleine Taktunterschiede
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

// Wird vom Bluetooth-Stapel aufgerufen: frame_count Stereo-Samples liefern.
// Was I²S nicht rechtzeitig liefert, wird mit Stille aufgefüllt (z. B. wenn die Quelle pausiert).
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

// ---- Geräteauswahl (wie in Schritt 1) ----------------------------------------------------------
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
  if (i >= 0) {
    strlcpy(geraete[i].name, (name && name[0]) ? name : "(ohne Namen)", sizeof(geraete[i].name));
    geraete[i].rssi = rssi;
  }
  return i >= 0 && i == auswahl;
}

void suche_geaendert(esp_bt_gap_discovery_state_t zustand) {
  if (zustand == ESP_BT_GAP_DISCOVERY_STOPPED && !verbunden)
    liste_zeigen = true;
}

void verbindung_geaendert(esp_a2d_connection_state_t zustand, void *) {
  verbunden = (zustand == ESP_A2D_CONNECTION_STATE_CONNECTED);
  Serial.printf("Verbindung: %s\n", a2dp.to_str(zustand));
}

void audio_geaendert(esp_a2d_audio_state_t zustand, void *) {
  Serial.printf("Audio: %s\n", a2dp.to_str(zustand));
}

static void liste_ausgeben() {
  if (anzahl == 0) {
    Serial.println("Noch keine Audio-Geräte gefunden – Headset im Kopplungsmodus?");
    return;
  }
  Serial.println("\nGefundene Audio-Geräte:");
  for (int i = 0; i < anzahl; i++) {
    const Geraet &g = geraete[i];
    Serial.printf(" %2d) %-32s %02X:%02X:%02X:%02X:%02X:%02X  %4d dBm%s\n", i + 1, g.name, g.adresse[0],
                  g.adresse[1], g.adresse[2], g.adresse[3], g.adresse[4], g.adresse[5], g.rssi,
                  i == auswahl ? "  <- gewählt" : "");
  }
  if (auswahl < 0)
    Serial.println("Nummer eingeben und Enter drücken:");
}

static void eingabe_pruefen() {
  if (!Serial.available())
    return;
  String zeile = Serial.readStringUntil('\n');
  zeile.trim();
  if (zeile.equalsIgnoreCase("l")) {
    liste_ausgeben();
    return;
  }
  if (zeile.equalsIgnoreCase("s")) {
    static uint32_t letzte_bytes = 0, letzte_zeit = 0;
    const uint32_t jetzt = millis(), b = bytes_gelesen;
    const float sek = (jetzt - letzte_zeit) / 1000.0f;
    Serial.printf("I²S: %.0f Byte/s (erwartet %u bei laufender Musik), Aussetzer: %u\n",
                  letzte_zeit ? (b - letzte_bytes) / sek : 0.0f, (unsigned) (ABTASTRATE * 4), (unsigned) aussetzer);
    letzte_bytes = b;
    letzte_zeit = jetzt;
    return;
  }
  const int nr = zeile.toInt();
  if (nr < 1 || nr > anzahl) {
    Serial.printf("Ungültige Eingabe \"%s\".\n", zeile.c_str());
    return;
  }
  auswahl = nr - 1;
  Serial.printf("Gewählt: %s – verbinde bei der nächsten Suchrunde (bis ca. 13 s) ...\n", geraete[auswahl].name);
}

void setup() {
  Serial.begin(115200);
  i2s_starten();
  Serial.println("I²S-Eingang bereit (BCLK 26, WS 25, Daten 22). Suche Audio-Geräte ...");
  a2dp.set_auto_reconnect(false);
  a2dp.set_ssid_callback(geraet_gefunden);
  a2dp.set_discovery_mode_callback(suche_geaendert);
  a2dp.set_on_connection_state_changed(verbindung_geaendert);
  a2dp.set_on_audio_state_changed(audio_geaendert);
  a2dp.set_data_callback_in_frames(von_i2s);
  a2dp.set_volume(110);  // 0..127; die eigentliche Lautstärke regelt die Quelle (HA/Music Assistant)
  a2dp.start();
}

void loop() {
  if (liste_zeigen) {
    liste_zeigen = false;
    liste_ausgeben();
  }
  eingabe_pruefen();
  delay(50);
}
