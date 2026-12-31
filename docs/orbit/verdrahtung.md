# Orbit – Verdrahtung

Stand: 30.12.2026 – Plan, noch nicht aufgebaut. Werte mit „prüfen“ am echten Bauteil nachmessen.

Ein ESP (das CrowPanel) macht alles: Anzeige, Drehrad, Wecker, Mikrofon, Sprachassistent und Musik. Kein zweiter ESP,
nichts an der Klinkenbuchse des Flex, keine Änderung an den Platinen.

## Übersicht

```mermaid
flowchart LR
  USB["USB-C-Buchse<br/>5 V, 3 A"] --> V["Verteiler 5 V / GND<br/>(Klemmleiste, sternförmig)<br/>+ Elko 1000 µF"]
  V -->|"5 V"| AD["J10-Adapter<br/>(FPC 12-polig, 0,5 mm)"]
  AD ---|"FPC 12-polig"| CP["CrowPanel 2,1&quot; Rotary<br/>(ESP32-S3)"]
  V -->|"5 V"| FX["reSpeaker Flex<br/>(XVF3800)"]
  V -->|"5 V, 0,5 mm²"| AL["MAX98357A links"]
  V -->|"5 V, 0,5 mm²"| AR["MAX98357A rechts"]
  AD ---|"I²S: BCLK, WS,<br/>Ton hin, Mikrofon zurück"| FX
  AD -->|"I²S: BCLK, WS, Ton<br/>(parallel)"| AL
  AD -->|"I²S: BCLK, WS, Ton<br/>(parallel)"| AR
  AL --> LL["Lautsprecher links<br/>8 Ω / 1 W"]
  AR --> LR["Lautsprecher rechts<br/>8 Ω / 1 W"]
  FX ---|"FPC 24-polig"| MIC["Mikrofon-Ring<br/>(unter dem Deckel)"]
  CP ---|"I²C, 4-Pin-Stecker"| RTC["PCF8563 Uhr<br/>+ Knopfzelle"]
```

## Warum der FPC-Stecker J10?

Fast alle GPIOs des CrowPanel gehen an das RGB-Display. Der I²C-Bus (GPIO38/39) ist von Touch-Controller und
PCF8574-Expander belegt, er taugt nicht für I²S. Der 12-polige FPC-Stecker J10 auf der Rückseite führt aber vier
Leitungen, die sich für I²S nutzen lassen (aus dem Elecrow-Schaltplan `ESP32_Display_2.1(K)_Main_V1.0`):

| J10-Pin | Netz im Schaltplan | GPIO | Weg zum ESP |
|---|---|---|---|
| 1, 2 | VCC_5V | – | 5 V-Versorgung des Panels |
| 3 | UART0_RXD0- | GPIO44 | über Pegelwandler (BSN20, 10 kΩ nach 5 V) |
| 4 | UART0_TXD0- | GPIO43 | über Pegelwandler (BSN20, 10 kΩ nach 5 V) |
| 5, 6 | GPIO39-SCL- / GPIO38-SDA- | 39 / 38 | I²C über Pegelwandler (Touch, PCF8574) |
| 7 | USB-D- | GPIO19 | direkt (10 Ω) |
| 8 | USB-D+ | GPIO20 | direkt (10 Ω) |
| 9 | RESET | CHIP_PU | |
| 10 | GPIO0 | GPIO0 | Boot-Taste |
| 11, 12 | GND | – | |

Im I²S-Modus liefert der XVF3800 den Takt. Das CrowPanel braucht also drei Eingänge (BCLK, WS, Mikrofon) und
**einen** Ausgang (Ton). Der Ausgang muss auf einen direkten Pin: Über die Pegelwandler kämen 5 V am XVF3800 und an
den MAX98357A an.

## I²S-Belegung

| Signal | J10-Pin | CrowPanel-GPIO | reSpeaker Flex (XIAO-Pad) | MAX98357A |
|---|---|---|---|---|
| Ton (ESP → XVF3800) | 7 | GPIO19, Ausgang | D7 (ESP-TX) | DIN |
| WS | 8 | GPIO20, Eingang | D8 | LRC |
| BCLK | 4 | GPIO43, Eingang | D9 | BCLK |
| Mikrofon (XVF3800 → ESP) | 3 | GPIO44, Eingang | D6 (ESP-RX) | – |
| GND | 11 | GND | GND | GND |

XIAO-Pads laut Seeed-Beispiel für Flex + XIAO, vor dem Löten am Board prüfen.

**Je ein 1-kΩ-Widerstand** in der Leitung zu J10-Pin 3 und Pin 4, zwischen Flex und Adapter (auf der Adapterplatine
oder im Kabel, nicht auf dem Panel). Er

- begrenzt den Strom, solange der ESP beim Booten kurz auf GPIO43 (TX) sendet,
- hält die 5-V-Pull-ups der Pegelwandler vom XVF3800 fern.

BCLK und Mikrofon laufen beide durch einen Pegelwandler und kommen deshalb gleich verzögert an. Der Ton geht über
einen direkten Pin. Bei 16 kHz ist das unkritisch, bei 48 kHz muss der Test zeigen, dass es stabil läuft.

**Folgen für die Firmware:**

- Der Logger hat keinen Kabelweg mehr (UART0 und USB sind I²S): `logger: baud_rate: 0`, Log über WLAN.
- Geflasht wird per OTA. Zur Rettung den Original-USB-Adapter wieder an J10 stecken.

**J10-Adapter:** eigene Verteilerplatine mit FPC-Buchse (12-polig, 0,5 mm), den zwei 1-kΩ-Widerständen, I²C für Uhr
und Projektor-Expander und dem 5-V-Stern – Schaltplan und Stückliste in [adapter-j10.md](adapter-j10.md).

## Ton: Mono über zwei MAX98357A

Beide MAX98357A hängen **parallel** an der Ton-Leitung. So kennt der XVF3800 das Abgespielte als Referenz für die
Echounterdrückung, die Verstärker hören nur mit.

Die Lautsprechermitten liegen rund 16 cm auseinander. Auf dem Nachttisch ist davon kaum Stereo zu hören. Darum
spielen beide Verstärker **Mono (L+R)**:

- **SD-Pin unbeschaltet lassen.** Das Breakout hat einen Pull-up am SD-Pin, der laut Datenblatt die Mischung L+R ergibt
  (Spannung am SD-Pin zwischen 0,16 und 0,77 V, mit Multimeter prüfen).
- Beide MAX98357A sind gleich beschaltet, jeder treibt einen Lautsprecher.

**Lautstärke (GAIN-Pin):** Die Lautsprecher aus dem Medion-Radio vertragen nur **8 Ω / 1 W**. Der MAX98357A schafft an
5 V und 8 Ω etwa 1,8 W, also zu viel. Deshalb die kleinste Verstärkung wählen (laut Datenblatt 3 dB: GAIN über 100 kΩ
an VIN, prüfen) und zusätzlich die Höchstlautstärke in ESPHome begrenzen.

**Lage:** Jeder MAX98357A sitzt in seiner Lautsprecher-Kammer, hinter dem Lautsprecher. Durch den Kabel-Ausschnitt der Trennwand gehen nur 5 V, GND und die drei I²S-Leitungen (J2a/J2b am [Adapter](adapter-j10.md)).

**Lautsprecher:** an die Schraubklemme des jeweiligen MAX98357A. Beide gleich gepolt anschließen, sonst löschen sie
sich im Bass gegenseitig aus. Leitungen durch die Kabel-Ausschnitte der Trennwände.

## Stromversorgung

Alles hängt an einer USB-C-Buchse mit 5 V. Bei Bass-Spitzen ziehen die Verstärker kurz viel Strom. Hängen alle an
einer durchgeschleiften Leitung, sinkt die Spannung am Display und am ESP: Das Display flackert, oder der ESP startet
neu. Deshalb:

- **Netzteil:** 5 V, mindestens 3 A, USB-C. Die Buchse braucht 5,1 kΩ an CC1 und CC2 nach GND, damit ein USB-C-Netzteil
  überhaupt 5 V liefert. Das Bntunki-Breakout hat die Widerstände meist schon drauf, bitte prüfen.
- **Sternförmig verteilen:** Von der Buchse ein kurzes, dickes Paar (0,5 mm² / AWG 20) zu einem Verteiler, z. B. einer
  kleinen Klemmleiste oder WAGO 221. Von dort bekommt jeder Verbraucher ein eigenes Paar. Nie von einem Board zum
  nächsten weiterschleifen.
- **Puffer-Elko:** 1000 µF / 10 V am Verteiler, mit kurzen Beinen. Er fängt die Spitzen der Verstärker ab.
- **Leitungen:** Zuleitung und Verstärker 0,5 mm², Adapter und Flex 0,25 mm² reichen.

| Verbraucher | Anschluss | Strom (geschätzt) |
|---|---|---|
| CrowPanel 2,1" | J10-Pin 1 und 2 über den Adapter | ca. 0,3–0,5 A |
| reSpeaker Flex | 5 V über den PH2.0-Stecker (5V / D- / D+ / GND, nur 5V und GND belegen) oder USB-C; die 12-V-Klemme bleibt frei, sie versorgt nur den nicht genutzten Onboard-Verstärker | ca. 0,3 A |
| 2 × MAX98357A | VIN 5 V, je ein eigenes Paar | je bis ca. 0,4 A in Spitzen |
| PCF8563 | 5 V vom I²C-Stecker des CrowPanel | vernachlässigbar |
| **Summe** | | **ca. 1,5 A Spitze** → 3 A Netzteil hat Reserve |

## Mikrofon

- Mikrofon-Ring (unter dem Deckel) per beiliegendem 24-poligem Flachbandkabel an den FPC-Stecker „MIC“ des Flex.
- Kabel im Mittelfach in die offene Klammer an der rechten Trennwand einhängen.

## Uhr (PCF8563)

Der Wecker soll auch ohne WLAN und Home Assistant klingeln. Die Uhr hängt am I²C-Stecker des CrowPanel:

| PCF8563 | CrowPanel 4-Pin-I²C-Stecker |
|---|---|
| VCC | 5 V (der Stecker ist auf 5 V gewandelt; der PCF8563 läuft mit 1–5,5 V) |
| GND | GND |
| SDA | GPIO38 |
| SCL | GPIO39 |

Am selben Bus hängen Touch (0x15) und PCF8574 (0x21). Der PCF8563 hat 0x51, das passt. Beim Modul prüfen, ob es eine
Ladeschaltung für die Knopfzelle hat (bei einer CR2032 entfernen).

## Offene Punkte

- [ ] Flex: 48-kHz-Firmware (`respeaker_flex_i2s_c48k2ch`) über J10 stabil? Sonst bleibt es bei 16 kHz.
- [ ] Bei 48 kHz: Mikrofon für die Aufwachwort-Erkennung auf 16 kHz umrechnen (in ESPHome klären)
- [ ] J10-Adapter: erst als Lochraster-Variante testen, dann eigene Platine ([adapter-j10.md](adapter-j10.md))
- [ ] Flex läuft stabil nur mit 5 V (ohne 12-V-Klemme)?
- [ ] XIAO-Pads für I²S am Flex nachprüfen
- [ ] MAX98357A: Spannung am SD-Pin messen (Mono), GAIN auf 3 dB
- [ ] CC-Widerstände am USB-C-Breakout prüfen
- [ ] PCF8563: Ladeschaltung prüfen
