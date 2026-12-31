# Orbit – J10-Adapter (Verteilerplatine)

Stand: 31.12.2026 – Entwurf, noch nicht gebaut. Grundlage: Elecrow-Schaltplan `ESP32_Display_2.1(K)_Main_V1.0`
und Datenblatt des FPC-Steckers (Repo `ChristophCaina/CrowPanel-2.1inch-…`, Ordner `Datasheet`).

Eine kleine Platine im Mittelmodul, die alles zusammenführt:

- **FPC-Buchse für J10** des CrowPanels (12-polig, 0,5 mm)
- **I²S** zum reSpeaker Flex und zu den zwei MAX98357A (in den Lautsprecher-Kammern)
- **I²C** für PCF8563 (Uhr) und PCF8574 (Projektor) – J10 führt den I²C-Bus mit, der MX1.25-Stecker am Panel bleibt frei
- **5-V-Stern** mit Puffer-Elko: Eingang von der USB-C-Buchse, Abgänge zu Panel, Flex und Verstärkern

## Erst testen, dann Platine bestellen

BCLK und Mikrofon kommen über die Pegelwandler des Panels (BSN20 mit je 10 kΩ nach 5 V bzw. 3,3 V) am ESP an. Die
steigende Flanke ist dadurch langsam. Bei 16 kHz sollte das reichen, bei 48 kHz ist es knapp. **Bevor eine eigene
Platine gefertigt wird**, deshalb einmal mit Variante A (unten) aufbauen und I²S mit Flex und einem MAX98357A testen.
Erst danach Variante B bestellen.

## Daten der Stecker

| Stecker | Typ | Raster | Passendes Gegenstück |
|---|---|---|---|
| J10 am CrowPanel | XKB X05C20, 12-polig, Bauhöhe 2,0 mm | 0,5 mm | FFC 12-polig, 0,5 mm, 0,3 mm dick, Kontaktenden 3 mm |
| I2C / UART am CrowPanel | ZX-MX 1.25-4P | 1,25 mm | MX1.25-4P (Molex-PicoBlade-kompatibel) – wird mit dem Adapter nicht gebraucht |

## J10-Belegung (Panel-Seite)

| J10 | Netz | Pegel an J10 | Verwendung im Orbit |
|---|---|---|---|
| 1, 2 | VCC_5V | 5 V | Versorgung des Panels (zusammen max. 1 A, Stecker 0,5 A je Kontakt) |
| 3 | UART0_RXD0 → GPIO44 | 5 V-Seite des Pegelwandlers (10 kΩ nach 5 V) | I²S Mikrofon (XVF3800 → ESP), **über 1 kΩ** |
| 4 | UART0_TXD0 → GPIO43 | 5 V-Seite des Pegelwandlers (10 kΩ nach 5 V) | I²S BCLK (XVF3800 → ESP), **über 1 kΩ** |
| 5 | SCL (GPIO39) | 5 V-Seite (Pull-ups auf dem Panel) | I²C für Uhr und Projektor-Expander |
| 6 | SDA (GPIO38) | 5 V-Seite (Pull-ups auf dem Panel) | I²C für Uhr und Projektor-Expander |
| 7 | USB-D− → GPIO19 | 3,3 V, direkt | I²S Ton (ESP → XVF3800 und MAX98357A) |
| 8 | USB-D+ → GPIO20 | 3,3 V, direkt | I²S WS (XVF3800 → ESP und MAX98357A) |
| 9 | RESET | 3,3 V | auf eine Stiftleiste (Rettung/Flashen), sonst offen |
| 10 | GPIO0 | 3,3 V | auf eine Stiftleiste (Rettung/Flashen), sonst offen |
| 11, 12 | GND | – | Masse |

Die genaue Pin-Zählung (Pin 1 links/rechts) am Panel und an der Adapter-Buchse vor dem Löten mit dem Multimeter prüfen:
Pin 1/2 müssen 5 V haben, 11/12 Durchgang zu GND.

## Schaltplan

```
                         ┌──────────────── Adapter ────────────────┐
 CrowPanel J10           │                                          │
  1,2  5V  ──────────────┼──●──────────────────────── X1: 5 V Eingang (von USB-C)
                         │  │   C1 1000 µF/10 V  C2 100 nF          │
                         │  ├──┤├──┐            ┤├───┐              │
                         │  │      GND               GND            │
                         │  ├──────────────────────── X2: 5 V Flex
                         │  ├──────────────────────── X3: 5 V MAX links
                         │  ├──────────────────────── X4: 5 V MAX rechts
                         │  └──────────────────────── J3/J4: 5 V Uhr / Expander
  3    MIC ──────────────┼── R1 1 kΩ ──────────────── J1-4: Mikrofon (Flex D6)
  4    BCLK ─────────────┼── R2 1 kΩ ──●───────────── J1-3: BCLK (Flex D9)
                         │             ├───────────── J2a-3 / J2b-3: BCLK MAX
  7    TON ──────────────┼─────────────┼──●────────── J1-1: Ton (Flex D7)
                         │             │  └────────── J2a-4 / J2b-4: DIN MAX
  8    WS ───────────────┼──●──────────┼───────────── J1-2: WS (Flex D8)
                         │  └──────────┼───────────── J2a-5 / J2b-5: LRC MAX
  5,6  SCL/SDA ──────────┼─────────────┼───────────── J3 / J4: SCL, SDA
  9,10 RESET/GPIO0 ──────┼─────────────┼───────────── J5: Stiftleiste (Rettung)
  11,12 GND ─────────────┼─ Massefläche ──────────── alle GND
                         └──────────────────────────────────────────┘
```

Wichtig:

- **BCLK für die Verstärker** wird **vor** R2 abgegriffen, also direkt vom Flex. So bekommen die MAX98357A den sauberen
  Takt des XVF3800 und nicht die langsame Flanke hinter dem Pegelwandler.
- **R1/R2 (1 kΩ)** sitzen zwischen Flex und J10: Sie begrenzen den Strom, solange der ESP beim Booten kurz auf GPIO43
  sendet, und halten die 5-V-Pull-ups des Panels vom XVF3800 fern.
- **Ton und WS** gehen direkt (3,3 V), kein Widerstand.
- Die 5-V-Abgänge sind ein **Stern**: jeder Verbraucher ein eigenes Paar, nichts weiterschleifen.

## Anschlüsse am Adapter

| Name | Stecker | Pins | Kabel zu |
|---|---|---|---|
| X1 | Schraubklemme 2-polig, 5,08 mm | 5 V, GND | USB-C-Buchse (0,5 mm²) |
| X2 | Schraubklemme 2-polig, 5,08 mm | 5 V, GND | reSpeaker Flex (PH2.0-Stecker, nur 5V/GND) |
| X3, X4 | Schraubklemme 2-polig, 5,08 mm | 5 V, GND | MAX98357A links / rechts (0,5 mm²) |
| J1 | JST-XH 5-polig | Ton, WS, BCLK, Mikrofon, GND | Flex, XIAO-Pads D7, D8, D9, D6 (an den Pads gelötet) |
| J2a, J2b | JST-XH 4-polig | GND, BCLK, DIN, LRC | MAX98357A links / rechts (durch die Trennwände) |
| J3 | JST-XH 4-polig | 5 V, GND, SDA, SCL | PCF8563 (Uhr) |
| J4 | JST-XH 4-polig | 5 V, GND, SDA, SCL | PCF8574 (Projektor) |
| J5 | Stiftleiste 1×3, 2,54 mm | RESET, GPIO0, GND | nur zum Flashen/Retten |

## Stückliste

### Variante A – Lochraster (zum Testen, kein SMD-Feinlöten)

| Menge | Teil | Hinweis |
|---|---|---|
| 1 | FPC/FFC-Adapterplatine 12-polig, 0,5 mm → 2,54 mm, Buchse schon bestückt | gibt es als Set (0,5/1,0 mm, verschiedene Polzahlen) |
| 1 | FFC-Kabel 12-polig, 0,5 mm, 0,3 mm dick, ca. 10 cm, **Typ A und Typ B** | welcher Typ passt, hängt von der Kontaktseite der Adapter-Buchse ab |
| 1 | Lochrasterplatine ca. 50 × 40 mm | |
| 2 | Widerstand 1 kΩ, 1/4 W | R1, R2 (aus dem Sortiment) |
| 1 | Elko 1000 µF / 10 V (oder 16 V) | C1, kurze Beine |
| 1 | Keramik 100 nF | C2 (aus dem Sortiment) |
| 4 | Schraubklemme 2-polig, 5,08 mm | X1–X4 |
| 1 | JST-XH-Buchse 5-polig + Stecker | J1 |
| 4 | JST-XH-Buchse 4-polig + Stecker | J2a, J2b, J3, J4 |
| 1 | Stiftleiste 1×3 | J5 |
| – | Litze 0,5 mm² (5 V), 0,14–0,25 mm² (Signale) | |

### Variante B – eigene Platine (nach erfolgreichem Test)

Gleiche Schaltung, aber die FPC-Buchse sitzt direkt auf der Platine:

| Menge | Teil | Hinweis |
|---|---|---|
| 1 | FPC-Buchse XKB X05C20, 12-polig, 0,5 mm, H 2,0 mm (z. B. X05C2012TZ) | gleiche Buchse wie am Panel; LCSC-Nummer laut Dateiname des Datenblatts C397319 – vor der Bestellung prüfen |
| 2 | 1 kΩ, 0805 | R1, R2 |
| 1 | 100 nF, 0805 | C2 |
| 1 | Elko 1000 µF / 10 V, radial, Raster 5 mm | C1 |
| 4 | Schraubklemme 5,08 mm, 2-polig | X1–X4 |
| 1 / 4 | JST-XH 5-polig / 4-polig, liegend | J1 / J2a, J2b, J3, J4 |
| 1 | Stiftleiste 1×3 | J5 |

Platine: 2 Lagen, Unterseite durchgehende Massefläche, 5-V-Leiterbahnen mindestens 1 mm breit, I²S-Leitungen kurz und
nebeneinander mit GND daneben. Zwei Befestigungslöcher M3 für das Mittelmodul (Lochbild an die Platine anpassen, dann
trage ich die Dome ins Gehäuse ein).

## Prüfen beim Aufbau

- [ ] Pin 1 der FPC-Buchse am Adapter ↔ Pin 1 an J10 (5 V an 1/2, GND an 11/12) – erst ohne Flex und Verstärker einschalten
- [ ] Panel startet über den Adapter (5 V an J10-1/2)
- [ ] I²C: Uhr (0x51) und Expander (0x20) werden gefunden, Touch (0x15) und Panel-Expander (0x21) weiter da
- [ ] I²S mit 16 kHz: Ton aus einem MAX98357A, Mikrofon kommt an
- [ ] I²S mit 48 kHz (Flex-Firmware `respeaker_flex_i2s_c48k2ch`): stabil? Sonst bleibt es bei 16 kHz
