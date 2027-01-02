# Orbit – Player mit rundem Display und Drehring

Ein kleiner Musik-Player fürs Regal: zwei Lautsprecher in einem eigenen Gehäuse, rundes Display mit Drehring,
Wecker, Timer und die Sprachassistentin Luna. Die Lautsprecher stammen aus einem Medion-Uhrenradio
(MD 43562), das nur als Teilespender dient.

| Gerät | Datei | Stand |
|---|---|---|
| Elecrow CrowPanel 2,1" Rotary (ESP32-S3, 480 × 480, rund) | [`esphome/orbit.yaml`](../../esphome/orbit.yaml) | Oberfläche, Wecker und Timer laufen; Audio und Sprache folgen mit dem reSpeaker Flex |

Projektpakete: [`esphome/projects/orbit/`](../../esphome/projects/orbit/),
Board: [`esphome/boards/crowpanel_rotary_21.yaml`](../../esphome/boards/crowpanel_rotary_21.yaml).

**Bedienungsanleitung** mit allen Bildschirmen: [`bedienungsanleitung.md`](bedienungsanleitung.md)
(als PDF: siehe [PDF erzeugen](#pdf-der-bedienungsanleitung)).

---

## Inhalt

- [Funktionen im Überblick](#funktionen-im-überblick)
- [Bedienung in Kürze](#bedienung-in-kürze)
- [Home Assistant](#home-assistant)
- [Hardware](#hardware)
- [Aufbau der Dateien](#aufbau-der-dateien)
- [Installation](#installation)
- [Vorschau und Bilder](#vorschau-und-bilder)
- [In Arbeit](#in-arbeit)
- [FAQ](#faq)

---

## Funktionen im Überblick

| Bereich | Was der Orbit kann | Paket |
|---|---|---|
| **Uhr** | Startseite mit Uhrzeit, Datum und nächstem Wecker, Bogen am Rand = Lautstärke. Drehen stellt die Helligkeit (bei Musik oder während Luna spricht die Lautstärke), kurz Drücken zeigt die Feineinstellung in 1-%-Schritten | `ui.yaml` |
| **Menü** | Liste im Kreis mit goldenem Band: Medien, Wecker, Timer, Einstellungen. Blättern mit Drehring oder Wischen, öffnen mit Drücken oder Tippen | `bedienung.yaml` |
| **Schnellfeld** | Auf der Uhr nach links wischen: Helligkeit oder Lautstärke am Bogen, Mikrofon stumm | `schnellfeld.yaml` |
| **Timer** | Mehrere Timer, am Gerät (1–120 min) oder per Sprache gestellt, in einer Liste; laufen im Hintergrund weiter, der nächste klein auf der Uhr; Sensor „Timer“, Aktionen zum Stellen aus HA, am Ende Ereignis `esphome.orbit_timer` | `timer.yaml` |
| **Wecker** | Zwei Wecker mit Zeit, Wochentagen und ansteigender Lautstärke; einstellen am Gerät (Menü → Wecker) oder in HA; Klingel-Seite mit Schlummern und Aus; Schlummerdauer einstellbar | `common/wecker.yaml`, `wecker.yaml`, `wecker_menue.yaml` |
| **Nachtmodus** | Display zu festen Zeiten dunkler | `nachtmodus.yaml` |
| **Luna** | Gesicht der Sprachassistenz: Zuhören, Denken, Sprechen, Fertig, Fehler, Durchsage; Nase antippen für ein „Boop“ | `luna.yaml` |
| **Einstellungen** | Menü → Einstellungen: Helligkeit und Diagnose (Version, ESPHome, WLAN, IP, Laufzeit) | `einstellungen.yaml` |
| **Musik** | Player-Seite: kommt bei Musik nach vorne, Titel, Interpret · Album, Album-Cover (abschaltbar), Fortschritt, zurück/Pause/weiter, Drehrad = Lautstärke; Music Assistant über Sendspin. Menü → Medien: Radio-Favoriten und Bibliothek (Alben, Künstler, Playlists) | `player.yaml`, `medien.yaml` |
| **Sprache** | Luna ist in HA Sprachsatellit: Aufwachwort „Hey Luna“ auf dem Gerät (microWakeWord), Assist auch durch Halten, Durchsagen; I²S liegt auf den J10-Pins, ohne reSpeaker gibt der ESP den Takt selbst. Das echte Mikrofon folgt mit dem reSpeaker Flex (XVF3800) – [Sprachteil XVF3800](../audio/xvf3800.md) | `sprache.yaml` |

---

## Bedienung in Kürze

Ausführlich mit Bildern in der [Bedienungsanleitung](bedienungsanleitung.md).

Bedienkonzept (#353), auf jeder Seite gleich:

| Geste | Bedeutung |
|---|---|
| Drücken / Tippen | eine Ebene tiefer; sonst die Hauptaktion der Seite |
| Nach rechts wischen, „‹“ am linken Rand | eine Ebene zurück |
| Drehen = nach oben/unten wischen | blättern oder Wert ändern (nicht bei Helligkeit und Lautstärke) |
| Gedrückt halten (0,6 s, löst ohne Loslassen aus) | Sprachassistenz; beim Klingeln: Wecker aus |

Auf der Uhr: Drehen = Helligkeit (bei Musik oder während Luna spricht: Lautstärke), Drücken oder hoch/runter wischen =
Menü, nach links wischen = Schnellfeld. Einstellungen gibt es im Menü.

<table><tr>
<td><img src="bilder/orbit_start.png" width="150" alt="Uhr"></td>
<td><img src="bilder/orbit_menue.png" width="150" alt="Menü"></td>
<td><img src="bilder/orbit_schnellfeld.png" width="150" alt="Schnellfeld"></td>
<td><img src="bilder/orbit_timer.png" width="150" alt="Timer"></td>
</tr><tr>
<td><img src="bilder/orbit_wecker.png" width="150" alt="Wecker"></td>
<td><img src="bilder/orbit_wecker_klingelt.png" width="150" alt="Wecker klingelt"></td>
<td><img src="bilder/orbit_luna_zuhoeren.png" width="150" alt="Luna hört zu"></td>
<td><img src="bilder/orbit_einstellungen.png" width="150" alt="Einstellungen"></td>
</tr></table>

---

## Home Assistant

Das Gerät erscheint als ESPHome-Gerät `orbit`.

| Entität | Wozu |
|---|---|
| Zahl „Orbit Lautstärke“ | Lautstärke (bis das Audio da ist, nur die Anzeige) |
| Licht „Displayhelligkeit“ | Helligkeit, gleich wie am Drehring |
| Schalter „Orbit Mikrofon stumm“ | Sprachassistenz aus |
| „Orbit Nachtmodus“, „Orbit Nacht ab“, „Orbit Nacht bis“, „Orbit Nacht-Helligkeit“ | Nachtmodus |
| „Wecker 1/2“, „Wecker 1/2 Zeit“, „Wecker 1/2 Tage“, „Wecker 1/2 Mo … So“ | Wecker |
| „Wecker Lautstärke“, „Wecker Schlummerdauer“ | Weckton und Schlummern |
| „Wecker klingelt“, Tasten „Wecker schlummern“, „Wecker aus“ | Zustand und Bedienung aus HA (z. B. Dashboard, Automation) |
| Auswahl „Luna“ | jeden Zustand von Luna zeigen (zum Testen, bis die Sprachassistenz läuft) |
| Ereignis `esphome.orbit_timer` | Timer abgelaufen (braucht „Aktionen ausführen erlauben“) |

---

## Hardware

| Teil | Aufgabe |
|---|---|
| **Elecrow CrowPanel 2,1" Rotary** | ESP32-S3 mit PSRAM, rundes IPS-Display 480 × 480 mit Touch, Drehring mit Taster |
| **reSpeaker Flex (XVF3800)** | 4 Mikrofone im Ring, Echounterdrückung, I²S 48 kHz über den FPC-Stecker J10 |
| **2 × MAX98357A** | Verstärker, parallel am I²S-Bus (Mono) |
| 2 Lautsprecher 8 Ω / 1 W | aus dem Medion MD 43562 |
| PCF8563 mit Knopfzelle | Uhr läuft auch ohne Netz weiter |
| USB-C 5 V | Stromversorgung |

- Konzept und Herkunft: [`konzept.md`](konzept.md)
- Verdrahtung, Stromversorgung: [`verdrahtung.md`](verdrahtung.md)
- Adapter für J10: [`adapter-j10.md`](adapter-j10.md)
- Gehäuse (3D-Druck, PETG): [`hardware/projects/orbit/stl/`](../../hardware/projects/orbit/stl/)

---

> [!WARNING]
> Seit `sprache.yaml` (#355) sind GPIO19/20 (USB) und GPIO43/44 (UART0) I²S-Pins. Logs gibt es nur noch über das
> Netzwerk, Updates nur per OTA. Rettung über J10 mit GPIO0 und RESET ([`adapter-j10.md`](adapter-j10.md)).

## Aufbau der Dateien

```
esphome/
├── orbit.yaml                    Gerät: bindet alle Pakete ein
├── common/wecker.yaml            Wecker-Logik (zwei Wecker, Schlummern, ansteigende Lautstärke)
├── common/wecker/                je Wecker Zeit, Tage, Schalter
├── boards/crowpanel_rotary_21.yaml   Board: Display, Touch, Drehring, Hintergrundlicht
└── projects/orbit/
    ├── version.yaml              Projekt und Build-Nummer
    ├── ui.yaml                   Startseite, Schriften, Farben, Lautstärke und Helligkeit am Drehring
    ├── bedienung.yaml            Menü, Wischgesten, was der Drehring auf welcher Seite tut
    ├── schnellfeld.yaml          Schnellfeld (Helligkeit, Lautstärke, Mikrofon stumm)
    ├── timer.yaml                Timer
    ├── wecker.yaml               Wecker auf der Uhr, Drücken/Halten beim Klingeln
    ├── wecker_menue.yaml         Wecker-Liste, Bearbeiten, Klingel-Seite
    ├── nachtmodus.yaml           Nachtmodus
    ├── luna.yaml                 Luna, Gesicht der Sprachassistenz
    ├── einstellungen.yaml        Helligkeit und Diagnose
    ├── player.yaml               Player-Seite (Sendspin, Cover)
    ├── medien.yaml               Menü → Medien: Radio-Favoriten und Bibliothek (mit common/ma_bibliothek.yaml)
    └── bilder/                   Bilder der Oberfläche (z. B. das Menü-Band)
docs/orbit/
├── README.md                     diese Seite
├── bedienungsanleitung.md        Anleitung für Nutzer (auch als PDF)
└── bilder/                       Bildschirme aus der Vorschau, rund zugeschnitten
```

---

## Installation

1. Inhalt von `esphome/` nach `/config/esphome/` kopieren und dabei Ordner zusammenführen, nicht ersetzen.
   `secrets.yaml` bleibt dort und kommt nie ins Repo.
2. In ESPHome `orbit.yaml` bauen und flashen. Die Geräte laufen mit ESPHome dev (2027.1.0-dev).
3. In Home Assistant das Gerät hinzufügen. Für das Timer-Ereignis beim Gerät „Aktionen ausführen erlauben“
   einschalten.

---

## Vorschau und Bilder

Jeder PR mit Änderungen am Orbit bekommt eine Vorschau mit echtem LVGL (Workflow „Vorschau“,
[`tools/vorschau/host/orbit.py`](../../tools/vorschau/host/orbit.py)). Die Bilder landen im Branch `vorschau`.

Die Bilder dieser Seite und der Anleitung holt [`tools/doku/orbit_bilder.py`](../../tools/doku/orbit_bilder.py)
aus dem Branch `vorschau` und schneidet sie rund zu:

```bash
git fetch origin vorschau
python3 tools/doku/orbit_bilder.py                      # neueste Bilder
python3 tools/doku/orbit_bilder.py --bild orbit_timer=347   # ein Bild aus einem bestimmten PR
```

### PDF der Bedienungsanleitung

- **Automatisch:** Der Workflow „Bedienungsanleitung“ baut das PDF bei jeder Änderung an der Anleitung oder den
  Bildern auf `main` (und auf Knopfdruck unter Actions). Es hängt als Artefakt am Lauf.
- **Selbst:** `pip install markdown weasyprint`, dann
  `python3 tools/doku/anleitung_pdf.py docs/orbit/bedienungsanleitung.md`.

---

## In Arbeit

Sammel-Issue: #332 (Menü und Seiten).

| Issue / PR | Was |
|---|---|
| #335 | Player-Seite, sobald Musik läuft (wie bei TWOTW und Konsole) |
| #348 | Sprach-Postfach: Benachrichtigungen sammeln und auf Zuruf vorlesen |
| Audio | reSpeaker Flex und Verstärker einbauen, danach Weckton und Timer-Ton |

---

## FAQ

**Das Menü-Band zeigt Streifen.**
Das Display hat nur 16 Bit Farbe, und LVGL 9 dithert Verläufe nicht. Das Band ist deshalb ein vorbereitetes Bild
mit Dithering (`projects/orbit/bilder/orbit_menue_band.png`, erzeugt mit `tools/orbit/band_bild.py`). Stehen in
`bedienung.yaml` noch `bg_grad_color`-Zeilen aus einem älteren Stand, gibt es wieder Streifen.

**Das Display steht schief im Gehäuse.**
Im 3D-Modell gibt es beim Mittelmodul den Parameter „Ausrichtung des Displays“ (Grad, von vorne gesehen).

**Fehler „Error including file 'wecker/wecker.yaml'“.**
Es gibt zwei Wecker-Dateien: `common/wecker.yaml` (Logik) bindet `common/wecker/wecker.yaml` (ein Wecker) ein.
Steht der Inhalt der einen in der anderen, sucht ESPHome im falschen Ordner. Beide aus dem Repo neu kopieren.

**Der Drehring stellt auf der Uhr die Helligkeit statt der Lautstärke.**
So gewollt: Auf der Uhr gibt es sonst nichts zu stellen. Bei Musik oder während Luna spricht stellt er die
Lautstärke, sonst ist sie im Schnellfeld (auf der Uhr nach links wischen).

**Warum kommt beim Wecker und Timer kein Ton?**
Das Audio-Board (reSpeaker Flex mit Verstärkern) ist noch nicht eingebaut. Die Haken dafür sind schon da
(`wecker_ton_an`, `wecker_ton_aus`, `wecker_pegel` in `common/wecker.yaml`).
