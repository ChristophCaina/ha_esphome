// Bluetooth-Brücke – Schritt 1 (Variante mit Auswahlliste): Testton an ein ausgewähltes Bluetooth-Gerät
//
// Board:      klassischer ESP32 (ESP32-WROOM), NICHT S2/S3/C3/ESP8266
// Bibliothek: "ESP32-A2DP" von Phil Schatzmann
// Arduino:    Board "ESP32 Dev Module", Partition Scheme "Huge APP (3MB No OTA/1MB SPIFFS)"
//
// Ablauf:
//   1. Headset in den Kopplungsmodus bringen, Sketch flashen, seriellen Monitor öffnen
//      (115200 Baud, Zeilenende "Neue Zeile" oder "Beides").
//   2. Der ESP32 sucht laufend nach Audio-Geräten (Kopfhörer, Lautsprecher) und zeigt nach
//      jeder Suchrunde (ca. 13 s) eine nummerierte Liste.
//   3. Nummer eintippen und Enter drücken. Bei der nächsten Suchrunde verbindet er sich
//      mit diesem Gerät und spielt einen leisen 440-Hz-Ton.
//   Eingabe "l" zeigt die Liste sofort an.

#include <math.h>
#include "BluetoothA2DPSource.h"

static constexpr float TON_HZ = 440.0f;
static constexpr float ABTASTRATE = 44100.0f;
static constexpr int16_t LAUTSTAERKE = 3000;  // von 32767, also leise
static constexpr int MAX_GERAETE = 20;

struct Geraet {
  char name[64];
  esp_bd_addr_t adresse;
  int rssi;
};

BluetoothA2DPSource a2dp;
static Geraet geraete[MAX_GERAETE];
static volatile int anzahl = 0;
static volatile int auswahl = -1;          // Index in geraete[], -1 = noch keine Wahl
static volatile bool liste_zeigen = false;
static volatile bool verbunden = false;
static float phase = 0.0f;

int32_t testton(Frame *frames, int32_t frame_count) {
  const float schritt = 2.0f * PI * TON_HZ / ABTASTRATE;
  for (int i = 0; i < frame_count; i++) {
    const int16_t wert = (int16_t) (LAUTSTAERKE * sinf(phase));
    frames[i].channel1 = wert;
    frames[i].channel2 = wert;
    phase += schritt;
    if (phase > 2.0f * PI)
      phase -= 2.0f * PI;
  }
  return frame_count;
}

static int finde(const esp_bd_addr_t adresse) {
  for (int i = 0; i < anzahl; i++)
    if (memcmp(geraete[i].adresse, adresse, ESP_BD_ADDR_LEN) == 0)
      return i;
  return -1;
}

// Läuft im Bluetooth-Task für jedes gefundene Audio-Gerät; true = jetzt verbinden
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
  const int nr = zeile.toInt();
  if (nr < 1 || nr > anzahl) {
    Serial.printf("Ungültige Nummer \"%s\" – 1 bis %d erlaubt.\n", zeile.c_str(), (int) anzahl);
    return;
  }
  auswahl = nr - 1;
  Serial.printf("Gewählt: %s – verbinde bei der nächsten Suchrunde (bis ca. 13 s) ...\n",
                geraete[auswahl].name);
}

void setup() {
  Serial.begin(115200);
  Serial.println("Suche Audio-Geräte ... (Eingabe \"l\" zeigt die Liste)");
  a2dp.set_auto_reconnect(false);  // nicht automatisch mit dem zuletzt verbundenen Gerät verbinden
  a2dp.set_ssid_callback(geraet_gefunden);
  a2dp.set_discovery_mode_callback(suche_geaendert);
  a2dp.set_on_connection_state_changed(verbindung_geaendert);
  a2dp.set_data_callback_in_frames(testton);
  a2dp.set_volume(40);  // 0..127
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
