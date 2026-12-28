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
| **Mikrofon** | tendenziell mit Echounterdrückung (XMOS wie im Voice PE, z. B. ReSpeaker Lite), damit das Aufwachwort auch bei Musik klappt | noch offen |
| **Audio** | Stereo-Verstärker über I²S, z. B. 2× MAX98357A | – |
| **Gehäuse** | 3D-Druck (PETG), später evtl. Holz | – |
| **Strom** | USB-C, 5 V | – |

### Display-Kandidaten (zu prüfen)

Boards mit rundem Display und Drehrad gibt es fertig, z. B. von Waveshare („Knob“) oder M5Stack („Dial“).
Zu klären je Kandidat:

- Unterstützt ESPHome das Display und den Drehgeber?
- Sind genug Pins frei für I²S (Stereo-Verstärker) und das Mikrofon-Board?
- Größe und Auflösung passend zu den gesammelten Layouts?

### Mikrofon mit Echounterdrückung (zu prüfen)

- Board mit XMOS-Chip (z. B. ReSpeaker Lite): ESPHome-Konfigurationen gibt es aus der Community.
- Zu klären: Kann es selbst Stereo ausgeben, oder bleibt die Ausgabe beim ESP mit eigenem Verstärker?
  Die Echounterdrückung braucht das Wiedergabesignal als Referenz – das muss durch das XMOS-Board laufen.

## Audio und Lautsprecher

- Je Kanal etwa 1 W: Ein MAX98357A liefert an 8 Ω bis ca. 1,4 W → Verstärkung klein wählen (GAIN-Pin an VDD, 6 dB)
  und die maximale Lautstärke in ESPHome begrenzen.
- 48 kHz Stereo anstreben (eigener I²S-Bus für die Lautsprecher, nicht mit dem Mikrofon geteilt).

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
- [ ] Mikrofon-Variante festlegen (mit oder ohne Echounterdrückung)
- [ ] Lautsprecher an der Konsole probehören (im Radiogehäuse als Schallwand)
- [ ] Gehäuse mit zwei Kammern entwerfen
