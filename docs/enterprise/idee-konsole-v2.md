# Idee: Enterprise-Konsole v2 – herausnehmbares Display, ESPs im Modell

Stand: 19.12.2026 – **nur Idee**, Entscheidung später (wenn die Platinen nach badbooger da sind und der
ESP-NOW-Test aus PR #31 läuft). Der jetzige Aufbau (CrowPanel steuert alles) wird zuerst fertiggestellt.

## Auslöser

- Das CrowPanel hat eine Akku-Buchse (BAT, PH2.0) mit Lader; Akkustand über den STC8H (I²C 0x2F, PR #33)
- Wunsch: Display aus dem Fuß nehmen und z. B. in eine Tisch-Station setzen; der Akku überbrückt den Wechsel
- Problem im jetzigen Aufbau: am CrowPanel hängt alles fest (TV-Lautsprecher an SPK-L/R, LD2410B an UART3,
  PCM5102A an J7, später PCA9685 an I2C1, BT-Brücke) → ein Steckverbinder mit 10+ Kontakten,
  I²S und I²C vertragen wackelige Kontakte schlecht

## Konzept (angelehnt an [badbooger/Enterprise-D-lighting-effects](https://github.com/badbooger/Enterprise-D-lighting-effects), MIT)

- badbooger: **Bridge** (ESP32-S3, Untertasse, 18 LED-Gruppen + DY-SV17F-Soundplayer),
  **EngRoom** (XIAO ESP32-C3, Stardrive, 10 LED-Gruppen), **DataPad** (Waveshare ESP32-S3 7", LCARS mit LVGL,
  eigener Soundplayer) – ESP-NOW-Netz auf Kanal 1 ohne Router, WLAN nur für OTA
- Übertragen auf dieses Projekt:
  - **CrowPanel = DataPad**: nur Bedienoberfläche, herausnehmbar, spricht per ESP-NOW mit dem Modell
  - **ESPs im Modell statt PCA9685** (dreht die bisherige Stückliste um: „Bridge/EngRoom mit PCA9685 statt ESP“)
  - Licht und Effekt-Sounds kommen aus dem Modell bzw. Fuß und laufen weiter, auch wenn das Display woanders steht
  - Dock im Fuß und Tisch-Station: nur 5 V/GND über 2 Pogo-Kontakte
- Den Display-Halter jetzt schon so gestalten, dass das Panel später herausnehmbar sein kann, ohne das Holz neu
  zu sägen

## Offene Entscheidung

1. **badboogers Firmware übernehmen** (Arduino) für Bridge/EngRoom; das CrowPanel in ESPHome spricht sein
   ESP-NOW-Protokoll → schnell, HA sieht die Lichter nur indirekt
2. **Nur das Konzept übernehmen**, Bridge/EngRoom in ESPHome mit `espnow` + WLAN/HA → mehr Arbeit,
   dafür aus einem Guss mit diesem Repo

## Zu klären

- Audio: Effekte im Modell (eigener Player/DAC) oder weiter über die TV-Lautsprecher im Fuß
- Was bleibt im Fuß (Präsenzsensor, Lautsprecher, Line-Out) – eigener Fuß-ESP („Maschinenraum“)?
- Akku: eine 700-mAh-Zelle reicht für ca. 30–60 min; beim ersten Test ging das Board ohne USB sofort aus
  (Akku leer oder liefert zu wenig Strom) → nach dem Vollladen erneut testen, ggf. größere Zelle
  (≥ 2000 mAh oder 18650)
