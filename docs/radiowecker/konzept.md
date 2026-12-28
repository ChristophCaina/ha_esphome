# Radiowecker (Medion MD 43562) – Konzept

Ein ungenutztes Medion-Projektions-Uhrenradio wird zum ESPHome-Gerät: Internetradio und Musik über
Music Assistant (Sendspin), Uhr und Wecker aus Home Assistant. Der alte UKW-Empfang (Zimmerantenne)
war schlecht und fällt weg.

Stand: 28.12.2026 – Konzept, noch nichts bestellt.

## Entscheidung: kompletter Neubau

Vom Original bleiben nur **Gehäuse, Lautsprecher und Tasten**. Hauptplatine, LCD und Projektion fliegen raus.

- Die Projektion an die Decke hängt am Original-Prozessor und lässt sich nicht weiter nutzen.
- Der Hybrid (Original-Elektronik behalten, ESP dazu) wäre schneller, aber das alte Display
  kann nichts außer Uhr und Frequenz.

## Bestandsaufnahme Original

| Teil | Befund |
|---|---|
| Hauptplatine | „ZLS PJ1722 Main Board“, Ver A/2, März 2017 (braun), Uhrenquarz XT1, Stecker „TO KEY BOARD“ |
| Netzteil-/Verstärkerplatine | grün: Gleichrichter D1–D4 (AC1/AC2), Regler IC1/IC2, zwei 8-polige Verstärker U5/U6 (Testpunkte `L_SP`/`R_SP`) |
| Stecker | CON3 Strom · CON7 Lautsprecher 1 (weiß/schwarz) · CON8 Lautsprecher 2 (rot/schwarz) · CON9 Backup-Batterie |
| Lautsprecher | 2× 8 Ω / 1 W → **Stereo** |
| Netzteil | 6 V **Wechselspannung**, 600 mA (FAI SHING JV35A0600600) – wird ersetzt |
| Backup | CR2032 – entfällt (Uhrzeit über NTP) |
| Displayfenster | innen ca. 76 mm breit, ca. 23 mm hoch; LCD-Rahmen außen ca. 87–88 mm |
| Projektor | über Flachbandkabel an der Hauptplatine – entfällt |

## Neue Hardware

| Teil | Auswahl | Hinweis |
|---|---|---|
| Chip | ESP32-S3 mit 16 MB Flash / 8 MB PSRAM (N16R8), z. B. DevKitC-1 | Sendspin + Display + WLAN |
| Display | **3,12"-OLED 256×64, SSD1322, weiß**, SPI | aktive Fläche ca. 77 × 19 mm, Platine 100,5 × 33,5 × 6,3 mm; ESPHome `ssd1322_spi` |
| Audio | 2× MAX98357A (I²S) | je ein Kanal, Lautstärke begrenzen (siehe unten) |
| Strom | USB-C-Netzteil 5 V / 2 A + USB-C-Buchse im Gehäuse | ersetzt das 6-V-Wechselstrom-Netzteil |
| Optional | Helligkeitssensor BH1750 (I²C) | Display nachts automatisch dunkler |
| Optional | Mikrofon INMP441 | Sprachassistent – ohne Echounterdrückung, Aufwachwort bei Musik unzuverlässig |
| Halter | 3D-Druck (PETG) | Rahmen hinter dem Fenster, an den vorhandenen Dornen verschraubt |

Das 3,12"-OLED zeigt 16 Graustufen, keine Farbe. Farbige OLEDs gibt es in diesem Streifenformat nicht;
Uhr, Sender, Titel und Audio-Pegel gehen, Cover nur als kleines Graustufenbild.

## Pinbelegung (Vorschlag)

ESP32-S3 N16R8: GPIO35–37 sind vom PSRAM belegt, GPIO19/20 von USB; Strapping-Pins (0, 3, 45, 46) bleiben frei.

| Funktion | GPIO |
|---|---|
| OLED SPI CLK | 12 |
| OLED SPI MOSI | 11 |
| OLED CS | 10 |
| OLED DC | 9 |
| OLED RESET | 8 |
| I²S BCLK (beide MAX98357) | 5 |
| I²S LRCLK (beide) | 6 |
| I²S DOUT (beide) | 7 |
| Tasten | 1, 2, 4, 13, 14, 15, 16, 17, 18, 21 (je nach Belegung von „TO KEY BOARD“) |
| I²C SDA / SCL (BH1750, optional) | 38 / 39 |
| Mikrofon (optional, eigener I²S-Bus) | 40, 41, 42 |

## Audio: Lautstärke begrenzen

Ein MAX98357 schafft an 5 V und 8 Ω etwa 1,4 W, die Lautsprecher vertragen 1 W.

- Verstärkung klein wählen: GAIN-Pin an VDD (6 dB) statt Standard (9 dB, offen).
- Zusätzlich in ESPHome die maximale Lautstärke begrenzen.
- Kanalwahl über den SD-Pin des jeweiligen Moduls (links / rechts) laut Datenblatt bzw. Anleitung des Moduls.

## Funktionen (Software)

- Sendspin-Player in Music Assistant (Stereo), Internetradio über Radio Browser / TuneIn
- Uhr über NTP bzw. Home Assistant
- Wecker aus Home Assistant: Sender einschalten, langsam lauter
- Tasten: Lieblingssender, Ein/Aus, Lauter/Leiser, Schlummern
- Display: Uhr groß; bei Wiedergabe Sender/Titel und Pegel; nachts gedimmt oder aus

## Offene Punkte

- [ ] Belegung des Steckers „TO KEY BOARD“ (Anzahl Leitungen, Matrix oder je Taste eine Leitung)
- [ ] Platz für ESP-Board, Verstärker und USB-C-Buchse im Gehäuse festlegen
- [ ] Halterahmen für das OLED konstruieren
- [ ] Bestellung: OLED, ESP32-S3 N16R8, 2× MAX98357A, USB-C-Buchse/Netzteil
