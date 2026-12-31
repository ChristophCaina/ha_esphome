# Orbit – Konzept

Dritter Musik-Player neben Konsole und TWOTW: Stereo-Lautsprecher in einem eigenen, auf sie abgestimmten Gehäuse,
rundes Display mit Drehrad, Sprachassistent (Voice-Satellit) und Sendspin für Music Assistant.

Stand: 28.12.2026 – Konzept, erstes Gehäuse-Muster entworfen.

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
| **Display** | rund, mit Drehrad (Board mit Display im Drehknopf), Favorit: Elecrow CrowPanel 2,1" Rotary | Pins offen |
| **Chip** | ESP32-S3 mit PSRAM (meist schon auf dem Display-Board) | – |
| **Mikrofon** | reSpeaker XVF3800 (Echounterdrückung), Musik in 48 kHz durch das Board – siehe unten | geklärt, Test offen |
| **Audio** | XVF3800 per I²S, zwei MAX98357A parallel (Mono) | – |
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
- Musik und Sprache über **einen** Bus: ESP → XVF3800, zwei MAX98357A hören parallel mit und treiben die
  Lautsprecher (Mono). Die Echounterdrückung kennt so immer das Wiedergabesignal. Nichts an der Klinke.
- Bedarf am ESP: 4 Pins. Beim Elecrow 2,1" Rotary über den FPC-Stecker J10 (GPIO19/20/43/44), ohne Umbau –
  siehe [verdrahtung.md](verdrahtung.md).
- Variante: **Flex Zirkular** – der Mikrofon-Ring (ca. 73 mm) liegt hinter der Front um das Display, die Kernplatine
  sitzt per Flachbandkabel im Gehäuse. Innendurchmesser des Rings noch prüfen. Firmware: `respeaker_flex_i2s_c48k2ch`.

## Audio und Lautsprecher

- Je Kanal etwa 1 W: Verstärker so wählen bzw. einstellen, dass er an 8 Ω nicht mehr als ca. 1 W liefert, und die
  maximale Lautstärke in ESPHome begrenzen.
- Mono (L+R) über zwei MAX98357A: Die Lautsprecher liegen nur rund 16 cm auseinander, Stereo wäre kaum hörbar.
- 48 kHz, falls die Firmware über J10 stabil läuft, sonst 16 kHz.

Verdrahtung und Stromversorgung: [verdrahtung.md](verdrahtung.md).

## Gehäuse

Entwurf als 3D-Modell: [Orbit Gehäuse](https://claude.ai/artifact/Etw47B4mVo4hETw7WGBAn3) (STL-Export dort).

- 250 × 110 × 110 mm, PETG. Rahmen aus 4 Eckpfosten mit Nuten; Front, Rückwand und Seiten sind flache Platten,
  die von oben eingeschoben werden. Boden und Deckel sind mit 8 × M3 × 12 auf die Pfosten geschraubt.
- Lautsprecher (gemessen: Ø 55–56 mm mit Schaumring, 23 mm tief) werden wie im Radio von oben zwischen zwei Schienen
  mit Lippe eingeschoben. Unter jedem Lautsprecher ein Bassrohr Ø 12 mm (Abstimmung nur geschätzt, ca. 120 Hz).
- Je Lautsprecher eine geschlossene Kammer (ca. 0,65 l), Trennwände stecken in Leisten an Boden und Deckel.
- Stoffabdeckungen (Rahmen 60 × 98 mm mit Lautsprecherstoff) werden mit 4 Stiften auf die Front gesteckt.
- Display: Halter wird mit 3 × M2,5 an die Abstandshalter auf der Rückseite des CrowPanel geschraubt und mit
  2 × M3 auf zwei Dome der Front. Zum Ausprobieren gibt es einen Display-Einsatz als Muster.
- Mikrofon-Ring unter dem Deckel, 4 Löcher im Deckel (Lage noch zu prüfen).

## Bedienung

Möglichst alles über das Drehrad, Sprache als Alternative.

| Aktion | Wirkung |
|---|---|
| Drehen auf der Startseite | Lautstärke (Bogen am Rand) |
| Drehen im Menü | auswählen oder Wert ändern |
| Kurz drücken | Startseite: Menü öffnen; im Menü: öffnen oder bestätigen |
| Lang drücken | eine Ebene zurück |
| Doppelt drücken | Play/Pause, von überall |
| Display antippen | aufwecken, Wecker aus |
| 15 s nichts tun | zurück zur Startseite |

Menü als Ring: die Punkte liegen am Rand, Name und Symbol des gewählten Punkts in der Mitte.

- **Licht:** die zwei dimmbaren Lampen im Schlafzimmer. Lampe wählen, Drehen dimmt, Drücken schaltet an oder aus.
- **Musik:** Play/Pause, Weiter, Quelle
- **Radio:** Lieblingssender aus Music Assistant
- **Wecker:** Ein/Aus, Stunde, Minute, Tage, Weckton
- **Timer:** Minuten mit dem Rad, Drücken startet
- **Einstellungen:** Displayhelligkeit, Nicht stören, Info

## Wecker

Läuft auf dem Gerät, damit er auch klingelt, wenn Home Assistant gerade nicht erreichbar ist. Gemeinsames Paket
`common/wecker.yaml` für Orbit, Konsole und TWOTW:

- Weckzeit als `datetime` (Typ `time`) mit `on_time`, Ein/Aus-Schalter und Auswahl der Tage
- Weckton: Radio über Music Assistant mit steigender Lautstärke, lokaler Ton als Ersatz
- Schlummern 9 Minuten (Drehrad drücken), Aus per Display
- Per Sprache: eigener Satz in Home Assistant setzt die Weckzeit am Gerät (`datetime.set_value`)

## Projektor (optional)

Das Projektor-Modul des Radios ist eine eigene kleine Platine „KS-D1“: LCD-Treiber als Chip unter Harz (ohne Beschriftung),
16-poliges LCD, LED mit 100-Ω-Vorwiderstand (R90), 4-adriges Flachkabel. Optik: LED → LCD → Linsenrohr mit Fokusschieber.
Das Originalgehäuse ist beim Öffnen gebrochen, die Original-Hauptplatine läuft nicht mehr – die Ansteuerung wird daher
ausprobiert statt mitgelesen.

- Anbindung: zweites PCF8574-Modul am I²C-Bus (vorhanden, andere Adresse als die 0x21 auf dem CrowPanel), 3 Ausgänge:
  zwei Signale + LED über Transistor; am CrowPanel-PCF8574 ist nur P7 frei
- Erst testen: Adern zuordnen (Durchgang), dann mit einem freien ESP32-S3-Zero bei 3,3 V gängige Treiber-Protokolle
  (HT1621-artig, TM16xx) mit „alle Segmente an“ durchprobieren
- Bei 5-V-I²C und 3-V-Treiber je 10 kΩ in die Signalleitungen
- Halter wird neu gedruckt (Abstände vom alten Gehäuse übernehmen), Fenster im Deckel

## Offene Punkte

- [ ] Layouts für ein rundes Display sammeln
- [ ] Display-Board mit Drehrad auswählen (ESPHome-Unterstützung, freie Pins)
- [x] Mikrofon-Variante: XVF3800, 48-kHz-Master-Firmware, Musik durch das Board
- [x] Display-Board mit 4 freien Pins (I²S): CrowPanel über J10
- [ ] Lautsprecher an der Konsole probehören (im Radiogehäuse als Schallwand)
- [x] Gehäuse mit zwei Kammern entwerfen
- [ ] Display-Einsatz drucken und Optik prüfen
- [ ] Abstand der Display-Abstandshalter nachmessen
- [ ] Paket `common/wecker.yaml`
- [ ] Projektor: Adern der KS-D1 zuordnen, Treiber-Test mit ESP32-S3-Zero, Maße der Optik
