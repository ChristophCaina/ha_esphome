# Bluetooth-Brücke (klassischer ESP32)

ESPHome kann kein Bluetooth-Audio. Ein klassischer ESP32 (WROOM) übernimmt das:
Er nimmt Ton per I²S von einem ESPHome-Gerät an und schickt ihn per Bluetooth (A2DP)
an Kopfhörer oder Headset.

Arduino IDE: esp32-Paket von Espressif (ab 3.x), Bibliothek „ESP32-A2DP“ von Phil Schatzmann,
Board „ESP32 Dev Module“, Partition Scheme „Huge APP (3MB No OTA/1MB SPIFFS)“, Flash 4 MB.
Serieller Monitor: 115200 Baud, Zeilenende „Neue Zeile“.

| Sketch | Zweck |
|---|---|
| `schritt1_testton_auswahl` | Testton ans Headset, Gerät per Nummer aus einer Liste wählen (getestet mit Jabra Evolve2 65) |
| `schritt2_i2s_bruecke` | Ton per I²S annehmen (BCLK 26, WS 25, Daten 22) und ans Headset schicken |
| `schritt3_bruecke` | wie Schritt 2, dazu: gewähltes Gerät merken (verbindet nach dem Einschalten von selbst), Liste/Status per UART an ESPHome, Befehle vom Display |

## Schritt 3: Anschluss

| Brücke | Box3 | CrowPanel (J7) |
|---|---|---|
| GPIO26 (I²S-Takt) | G39 | IO2 (Pin 9) |
| GPIO25 (I²S-Wortsignal) | G40 | IO3 (Pin 11) |
| GPIO22 (I²S-Daten) | G41 | IO4 (Pin 13) |
| GPIO16 (RX) / GPIO17 (TX) | über USB-Kabel am USB-A-Port | IO5 TX → GPIO16, IO25 RX ← GPIO17 (Pin 15/17) |
| GND | GND | GND (Pin 7) |

ESPHome-Pakete: `bt_bruecke.yaml` (Logik, Entitäten) + `bt_bruecke_usb.yaml` (Box3) oder `bt_bruecke_uart.yaml` (CrowPanel),
Ton: `audio_bt_bridge.yaml`. Anzeige: Box3 Seite 07 „BLUETOOTH“, CrowPanel EINSTELLUNGEN → Reiter AUDIO.

Gegenstück in ESPHome: `esphome/projects/enterprise/audio_bt_bridge.yaml`.
