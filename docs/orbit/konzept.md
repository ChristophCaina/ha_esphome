# Orbit – Konzept

Dritter Musik-Player neben Konsole und TWOTW: Stereo-Lautsprecher in einem eigenen, auf sie abgestimmten Gehäuse,
rundes Display mit Drehrad, Sprachassistent (Voice-Satellit) und Sendspin für Music Assistant.

Stand: 28.12.2026 – Konzept, noch nichts bestellt.

## Herkunft

Die Lautsprecher stammen aus einem ungenutzten Medion-Projektions-Uhrenradio (MD 43562). Das Radio dient nur als
Teilespender, sein Gehäuse wird nicht weiterverwendet.

| Teil aus dem Radio | Verwendung |
|---|---|
| 2 Lautsprecher, je 8 Ω / 1 W, ca. 5 cm | **Orbit** (Stereo) |
| Projektor (kleines LCD + LED + Linse, per Flachbandkabel an der Hauptplatine) | vielleicht später – Ansteuerung unbekannt |
| Rest (Platinen, Netzteil 6 V Wechselspannung, LCD) | nicht verwendet |

## Bausteine

| Baustein | Richtung | Stand |
|---|---|---|
| **Display** | rund, mit Drehrad für die Lautstärke (Board mit Display im Drehknopf) | Kandidaten suchen, Layouts sammeln |
| **Chip** | ESP32-S3 mit PSRAM (meist schon auf dem Display-Board) | – |
| **Mikrofon** | reSpeaker XVF3800 (Echounterdrückung), Musik in 48 kHz durch das Board – siehe unten | geklärt, Test offen |
| **Audio** | Klinke des XVF3800 → kleiner Stereo-Verstärker (z. B. PAM8403) | – |
| **Gehäuse** | 3D-Druck (PETG), später evtl. Holz | – |
| **Strom** | USB-C, 5 V | – |

### Display-Kandidaten (zu prüfen)

Boards mit rundem Display und Drehrad gibt es fertig, z. B. von Waveshare („Knob“) oder M5Stack („Dial“).
Zu klären je Kandidat:

- Unterstützt ESPHome das Display und den Drehgeber?
- Sind genug Pins frei für I²S (Stereo-Verstärker) und das Mikrofon-Board?
- Größe und Auflösung passend zu den gesammelten Layouts?

### Mikrofon mit Echounterdrückung: XVF3800

Gewählt: reSpeaker XVF3800 (XMOS, 4 Mikrofone im Kreis, Echounterdrückung) – Details in
[Sprachteil XVF3800](../audio/xvf3800.md).

- XVF3800 mit **I²S-Master-Firmware 48 kHz**, ESP als `secondary`.
- Musik und Sprache über **einen** Bus: ESP → XVF3800 → Klinke → Stereo-Verstärker → die zwei Lautsprecher.
  Die Echounterdrückung kennt so immer das Wiedergabesignal.
- Bedarf am ESP: 4 Pins plus I²C → das Display-Board muss 4 freie Pins haben (beim Elecrow 2,1" Rotary nicht der Fall).
- Variante: **Flex Zirkular** – der Mikrofon-Ring (ca. 73 mm) liegt hinter der Front um das Display, die Kernplatine
  sitzt per Flachbandkabel im Gehäuse. Innendurchmesser des Rings noch prüfen. Firmware: `respeaker_flex_i2s_c48k2ch`.
- Rückfall, falls der Klang über den Board-Codec nicht reicht: Musik getrennt über eigenen DAC, XVF3800 bekommt eine
  16-kHz-Kopie als Referenz (zwei I²S-Busse).

## Audio und Lautsprecher

- Je Kanal etwa 1 W: Verstärker so wählen bzw. einstellen, dass er an 8 Ω nicht mehr als ca. 1 W liefert, und die
  maximale Lautstärke in ESPHome begrenzen.
- 48 kHz Stereo über das XVF3800.

## Gehäuse

Im Radio saßen die Lautsprecher offen im gemeinsamen Gehäuse. Für Orbit bekommt jeder Lautsprecher eine eigene Kammer:

- geschlossen, je ca. 100–200 ml, möglichst dicht, innen etwas Dämmwolle
- Kammern von der Elektronik getrennt
- Abstand der Lautsprecher so groß wie das Gehäuse zulässt (Stereo-Bild)
- später als Holzgehäuse nachbaubar: einfache Formen, Kammern als Einsätze

## Projektor (optional)

Ob sich der Projektor des Radios weiter nutzen lässt, ist offen: Er hängt per Flachbandkabel an der Original-Hauptplatine,
Ansteuerung und Belegung sind unbekannt. Erst angehen, wenn der Player läuft.

## Offene Punkte

- [ ] Layouts für ein rundes Display sammeln
- [ ] Display-Board mit Drehrad auswählen (ESPHome-Unterstützung, freie Pins)
- [x] Mikrofon-Variante: XVF3800, 48-kHz-Master-Firmware, Musik durch das Board
- [ ] Display-Board mit 4 freien Pins (I²S) plus I²C finden
- [ ] Lautsprecher an der Konsole probehören (im Radiogehäuse als Schallwand)
- [ ] Gehäuse mit zwei Kammern entwerfen
