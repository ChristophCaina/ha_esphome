# Orbit – Verdrahtung

Stand: 30.12.2026 – Plan, noch nicht aufgebaut. Werte mit „prüfen“ am echten Bauteil nachmessen.

## Offene Entscheidung: welcher ESP macht den Ton?

Das CrowPanel 2,1" Rotary hat für I²S **nicht genug freie Pins**. Fast alle GPIOs gehen an das RGB-Display. Frei
herausgeführt sind nur der UART-Stecker (GPIO43/44) und der I²C-Stecker (GPIO38/39, belegt von Touch und PCF8574).
Der reSpeaker braucht aber vier I²S-Leitungen (BCLK, LRCLK, Daten hin, Daten zurück) plus I²C.

| Variante | Aufbau | Bewertung |
|---|---|---|
| **A – XIAO auf dem Flex (empfohlen)** | Ein XIAO ESP32-S3 sitzt auf den Lötpads des reSpeaker Flex und macht den ganzen Ton: Mikrofon, Sprachassistent, Sendspin, Verstärker. Das CrowPanel ist nur Anzeige und Bedienung. Beide sind eigene ESPHome-Geräte und sprechen über ESP-NOW bzw. Home Assistant miteinander. | Seeed verdrahtet XIAO und XVF3800 schon auf der Platine, es gibt Beispiele. Zwei Geräte statt einem. |
| B – alles am CrowPanel | I²S über die zwei UART-Pins plus zwei weitere Pins, die erst gefunden werden müssten (Testpunkte, PCF8574 nur für langsame Signale). | Nach heutigem Stand nicht machbar. |

Der Plan unten geht von **Variante A** aus.

## Übersicht

```mermaid
flowchart LR
  USB["USB-C-Buchse<br/>5 V, 3 A"] --> V["Verteiler 5 V / GND<br/>(Klemmleiste, sternförmig)<br/>+ Elko 1000 µF"]
  V -->|"5 V, 0,5 mm²"| CP["CrowPanel 2,1&quot; Rotary<br/>(ESP32-S3, Anzeige + Drehrad)"]
  V -->|"5 V, 0,5 mm²"| FX["reSpeaker Flex<br/>(XVF3800 + XIAO ESP32-S3)"]
  V -->|"5 V, 0,5 mm²"| AL["MAX98357A links"]
  V -->|"5 V, 0,5 mm²"| AR["MAX98357A rechts"]
  FX -->|"I²S: BCLK, LRCLK, DIN<br/>(parallel)"| AL
  FX -->|"I²S: BCLK, LRCLK, DIN<br/>(parallel)"| AR
  AL --> LL["Lautsprecher links<br/>8 Ω / 1 W"]
  AR --> LR["Lautsprecher rechts<br/>8 Ω / 1 W"]
  FX ---|"FPC 24-polig"| MIC["Mikrofon-Ring<br/>(unter dem Deckel)"]
  CP ---|"I²C 3,3 V<br/>(4-Pin-Stecker)"| RTC["PCF8563 Uhr<br/>+ Knopfzelle"]
  CP -.->|"ESP-NOW / HA<br/>(kein Kabel)"| FX
```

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
- **Leitungen:** Zuleitung und Verstärker 0,5 mm², Display und Flex 0,25 mm² reichen.

| Verbraucher | Anschluss | Strom (geschätzt) |
|---|---|---|
| CrowPanel 2,1" | 5 V-Pin am Stecker hinten bzw. USB-C des Panels (prüfen, welcher 5 V annimmt) | ca. 0,3–0,5 A |
| reSpeaker Flex + XIAO | 5 V über den PH2.0-Stecker (5V / D- / D+ / GND) oder USB-C; die 12-V-Klemme bleibt frei, sie versorgt nur den nicht genutzten Onboard-Verstärker | ca. 0,3–0,5 A |
| 2 × MAX98357A | VIN 5 V, je ein eigenes Paar | je bis ca. 0,4 A in Spitzen |
| PCF8563 | 3,3 V vom CrowPanel-Stecker | vernachlässigbar |
| **Summe** | | **ca. 1,5 A Spitze** → 3 A Netzteil hat Reserve |

## Ton: reSpeaker Flex → MAX98357A

Beide MAX98357A hängen **parallel** an der I²S-Leitung, über die der XIAO die Wiedergabe an den XVF3800 schickt. So
kennt der XVF3800 das Abgespielte als Referenz für die Echounterdrückung, die Verstärker hören nur mit.

| MAX98357A | an (XIAO-Pad auf dem Flex) | Signal |
|---|---|---|
| BCLK | D9 / GPIO8 | Bittakt |
| LRC | D8 / GPIO7 | Links/Rechts-Takt |
| DIN | D7 / GPIO44 | Wiedergabe XIAO → XVF3800 |
| VIN | Verteiler 5 V | |
| GND | Verteiler GND | |
| SD | siehe unten | Kanal |
| GAIN | siehe unten | Verstärkung |

Pinbelegung laut Seeed-Beispiel für Flex + XIAO, vor dem Löten am Board prüfen.

**Kanal (SD-Pin)**, laut MAX98357A-Datenblatt, vor dem Löten gegenprüfen:

- links: SD direkt an VIN (über 1,4 V)
- rechts: SD auf 0,77–1,4 V, über einen Widerstand gegen den Pull-up des Breakouts. Den Wert erst festlegen, wenn
  das Breakout da ist (Pull-up nachmessen).
- ohne Beschaltung mischt das Breakout meist beide Kanäle zu Mono

**Lautstärke (GAIN-Pin):** Die Lautsprecher aus dem Medion-Radio vertragen nur **8 Ω / 1 W**. Der MAX98357A schafft an
5 V und 8 Ω etwa 1,8 W, also zu viel. Deshalb die kleinste Verstärkung wählen (laut Datenblatt 3 dB: GAIN über 100 kΩ
an VIN, prüfen) und zusätzlich die Höchstlautstärke in ESPHome begrenzen.

**Lautsprecher:** an die Schraubklemme des jeweiligen MAX98357A, + und − nicht vertauschen (sonst Phasenfehler,
dünner Bass). Leitungen durch die Kabel-Ausschnitte der Trennwände.

## Mikrofon

- Mikrofon-Ring (unter dem Deckel) per beiliegendem 24-poligem Flachbandkabel an den FPC-Stecker „MIC“ des Flex.
- Kabel im Mittelfach in die offene Klammer an der rechten Trennwand einhängen.

## Uhr (PCF8563)

Der Wecker soll auch ohne WLAN und Home Assistant klingeln. Die Weckzeit liegt auf dem CrowPanel, deshalb hängt die
Uhr dort:

| PCF8563 | CrowPanel 4-Pin-I²C-Stecker |
|---|---|
| VCC | 3,3 V |
| GND | GND |
| SDA | GPIO38 |
| SCL | GPIO39 |

Am selben Bus hängen schon Touch und PCF8574. Der PCF8563 hat die Adresse 0x51, das sollte keine Überschneidung geben.
Beim Modul prüfen, ob es eine Ladeschaltung für die Knopfzelle hat (bei einer CR2032 entfernen).

## CrowPanel ↔ XIAO

Kein Kabel nötig: Die beiden Geräte tauschen sich über ESP-NOW aus (Wecker klingelt, Lautstärke, Luna-Zustände), wie
Konsole und Wandpanel. Home Assistant ist der zweite Weg. Falls ESP-NOW nicht reicht, ist der UART-Stecker des
CrowPanel (GPIO43/44) frei für eine Kabelverbindung zu freien XIAO-Pins.

## Offene Punkte

- [ ] Entscheidung Variante A (XIAO auf dem Flex) – XIAO ESP32-S3 vorhanden oder bestellen
- [ ] Welcher 5-V-Eingang des CrowPanel darf von außen versorgt werden?
- [ ] Flex läuft stabil nur mit 5 V (ohne 12-V-Klemme)?
- [ ] XIAO-Pins für I²S am Flex nachprüfen
- [ ] MAX98357A: Pull-up an SD messen, Widerstand für rechts festlegen, GAIN auf 3 dB
- [ ] CC-Widerstände am USB-C-Breakout prüfen
- [ ] PCF8563: Ladeschaltung prüfen
