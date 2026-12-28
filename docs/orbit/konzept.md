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
| **Mikrofon** | reSpeaker XVF3800 (Echounterdrückung), Musik getrennt in 48 kHz – siehe unten | Ansteuerung prüfen |
| **Audio** | Stereo-Verstärker über I²S, z. B. 2× MAX98357A | – |
| **Gehäuse** | 3D-Druck (PETG), später evtl. Holz | – |
| **Strom** | USB-C, 5 V | – |

### Display-Kandidaten (zu prüfen)

Boards mit rundem Display und Drehrad gibt es fertig, z. B. von Waveshare („Knob“) oder M5Stack („Dial“).
Zu klären je Kandidat:

- Unterstützt ESPHome das Display und den Drehgeber?
- Sind genug Pins frei für I²S (Stereo-Verstärker) und das Mikrofon-Board?
- Größe und Auflösung passend zu den gesammelten Layouts?

### Mikrofon mit Echounterdrückung: XVF3800 + getrennter Musikweg

Gewählt: reSpeaker XVF3800 (XMOS, 4 Mikrofone im Kreis, Echounterdrückung) per **I²S** am ESP.

- Das XVF3800 arbeitet mit **höchstens 16 kHz**. Musik über seine Ausgänge (Klinke, JST-Lautsprecher) klänge dumpf
  (Töne nur bis ca. 8 kHz) – deshalb läuft die Musik **nicht** über das XVF3800.
- **Musik:** 48 kHz Stereo über einen eigenen DAC/Verstärker (I²S-Bus 1).
- **Sprache:** XVF3800 an I²S-Bus 2 mit 16 kHz – Mikrofon-Daten zum ESP, und als Referenz für die Echounterdrückung
  eine auf 16 kHz heruntergerechnete Kopie der Musik zum XVF3800.
- Der ESP32-S3 hat zwei I²S-Einheiten; Bedarf etwa 7 Pins plus I²C. In ESPHome: zweiter Lautsprecher-Ausgang mit
  Resampler für die Referenz.
- Größe: Standard-Platine ca. 99 mm rund, Flex-Variante (44 mm Mikrofonabstand) ca. 73 mm rund. Platz: oben auf dem
  Gehäuse, Mikrofone nach oben; der LED-Ring dient als Statusanzeige.
- Offen: Kann das XVF3800 die Referenz als eigenen I²S-Eingang annehmen, während die Mikrofon-Daten zurückkommen
  (Firmware-Modus, Kanäle)? Erst prüfen, dann Display-Board nach freien Pins auswählen.

## Audio und Lautsprecher

- Je Kanal etwa 1 W: Ein MAX98357A liefert an 8 Ω bis ca. 1,4 W → Verstärkung klein wählen (GAIN-Pin an VDD, 6 dB)
  und die maximale Lautstärke in ESPHome begrenzen.
- 48 kHz Stereo (eigener I²S-Bus für die Lautsprecher, nicht mit dem Mikrofon geteilt).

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
- [x] Mikrofon-Variante: XVF3800 mit getrenntem Musikweg (Weg 1)
- [ ] XVF3800: Referenz-Eingang und I²S-Modus prüfen
- [ ] Lautsprecher an der Konsole probehören (im Radiogehäuse als Schallwand)
- [ ] Gehäuse mit zwei Kammern entwerfen
