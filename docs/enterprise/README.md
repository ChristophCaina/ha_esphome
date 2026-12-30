# Enterprise-D – LCARS-Konsole (CrowPanel 9")

Die Konsole im Fuß des Fanhome-Modells der USS Enterprise NCC-1701-D. Sie steuert die
Beleuchtung des Modells, spielt Musik und Effekte, hört auf „Computer“ und zeigt alles im
LCARS-Stil aus „The Next Generation“.

Gerätedatei: [`esphome/enterprise-control-panel.yaml`](../../esphome/enterprise-control-panel.yaml)
Projektpakete: [`esphome/projects/enterprise/`](../../esphome/projects/enterprise/)

> Die Bilder unten sind aus der Oberflächen-Datei nachgezeichnet (Farben und Maße stimmen, Inhalte sind
> Beispielwerte; COMM und AUDIO neu mit `tools/vorschau/lvgl_vorschau.py`, Schrift dort leicht genähert).
> Auf dem Gerät zeichnet LVGL dieselben Seiten selbst.

---

## Inhalt

- [Hardware](#hardware)
- [Funktionen im Überblick](#funktionen-im-überblick)
- [Die Seiten](#die-seiten)
- [Bedienung und Abläufe](#bedienung-und-abläufe)
- [Home Assistant](#home-assistant)
- [Aufbau der Dateien](#aufbau-der-dateien)
- [Installation](#installation)
- [In Arbeit (offene PRs)](#in-arbeit-offene-prs)
- [FAQ](#faq)

---

## Hardware

| Teil | Aufgabe |
|---|---|
| **Elecrow CrowPanel Advanced 9" (ESP32-P4)** | 1024 × 600 IPS-Display mit Touch, 16 MB Flash, PSRAM, I²S-Verstärker für zwei Lautsprecher, PDM-Mikrofon |
| ESP32-C6 (auf dem Board) | WLAN 6 und Bluetooth für den P4 (`esp32_hosted`), dient auch als Bluetooth-Proxy für HA |
| microSD-Steckplatz (Rückseite) | Haupt-Theme und Videos von der Karte (teilt sich den SD-Host mit dem C6) |
| Akku an BAT (optional) | Akkustand, Spannung und Ladezustand über den Hilfsprozessor STC8H |
| **LD2410B** (an UART3) | Präsenzsensor: Display geht an, wenn jemand kommt |
| **2 × PCA9685** (später, I²C) | 27 Lichtkanäle im Modell: Untertasse, Stardrive, Gondeln. Bis dahin Dummy-Ausgänge |
| **PCM5102A-DAC** (an J7: IO2/IO3/IO4) | Line-Out (Cinch/Klinke) zur Anlage oder zum Verstärker |
| optional: USB-Dongle (z. B. Jabra Link) | Bluetooth-Headset: der Dongle koppelt selbst und meldet sich als USB-Soundkarte. Der USB-Anschluss des CrowPanels liefert keinen Strom → Hub mit Netzteil |

Kopfhörer per Bluetooth gehen nur über einen solchen Dongle: P4 und C6 können kein Bluetooth Classic.
Die frühere Bluetooth-Brücke (zusätzlicher klassischer ESP32) ist eingestellt.

Vollständige Stückliste zum Nachbauen (mit Netzteil, Beleuchtung, Audio, Mechanik):
[`stueckliste.md`](stueckliste.md).

Board-Paket mit allen Pins: [`esphome/boards/crowpanel_p4_9.yaml`](../../esphome/boards/crowpanel_p4_9.yaml),
Hintergrund: [`docs/hardware-referenz.md`](../hardware-referenz.md).

---

## Funktionen im Überblick

| Bereich | Was die Konsole kann | Paket |
|---|---|---|
| **Startsequenz** | TNG-Logo, Haupt-Theme und die Modell-Lichter gehen im Takt der Musik an: Positionslichter, Beacons, Navigation, Fenster Sektion für Sektion, Impuls, Deflektor, Warp mit finalem „Schlag“ | `startsequenz.yaml` |
| **Modell-Beleuchtung** | Positionslichter, Beacons, Navigation, Fenster (Untertasse / Stardrive), Impuls, Deflektor, Warpgondeln, Bussards, Torpedorampen. Energie je Sektion: Normal, Notstrom, kein Strom; Gondeln mit Ausfall-Flackern | `lights.yaml` |
| **Musik** | Music-Assistant-Player über Sendspin (wie der Voice PE): Titel, Interpret, Albumcover, Position und Länge mit Fortschrittsbalken, Vor/Zurück/Pause, Lautstärke, Pegelanzeige im Takt. Effekte senken die Musik kurz ab | `player.yaml`, `ui/cover_1024x600.yaml`, `audio_pegel.yaml` |
| **Musikausgang** | Intern / USB (automatisch: Dongle steckt → USB, sonst Lautsprecher) oder Line-Out; wählbar in HA und am Display (EINSTELLUNGEN → AUDIO). Nur die Musik wechselt, Effekte und Sprache bleiben intern | `audio_usb_media.yaml`, `audio_line_out.yaml`, `ui/ui_audio_ausgang.yaml` |
| **Effekt-Töne** | Tastentöne, Seitenwechsel, Display an/aus, Alarm, Torpedo, Warpsprung – alles lokal im Flash. Einzeln abspielbar über die HA-Aktion `sound_abspielen`. Solange Musik läuft, schweigen die Effekt-Töne (außer Roter Alarm, Timer-Alarm, Torpedo); Schalter „Effekt-Töne bei Musik“ holt sie zurück | `sounds.yaml` |
| **SD-Karte** | Haupt-Theme (`/audio/main_theme.mp3`) und Grafiken (`/img/`) von der Karte statt aus der Firmware, Dateiseite im Browser unter `http://<gerät>/sd` zum Hochladen | `sd_karte.yaml`, `sd_audio.yaml` |
| **Videos** | MJPEG-Videos von der SD-Karte auf der Seite HAUPTSCHIRM, im LCARS-Rahmen (704 × 396, 24 fps). Noch ohne Ton | `video.yaml`, `ui/video_1024x600.yaml` |
| **Sprachsteuerung** | Aufwachwort „Computer“ auf dem Gerät (microWakeWord) oder in HA, dann Home-Assistant-Assist. Frage und Antwort erscheinen auf der Computer-Seite | `sprache.yaml` |
| **Timer** | „Computer, stelle einen Timer auf 5 Minuten“: Anzeige oben links auf jeder Seite, gelber Alarm und Ton am Ende | `timer.yaml` |
| **Alarm** | Roter Alarm (Konsole rot, Schilde hoch, Alarmton), gelber Alarm für Timer | `ui/ui_1024x600.yaml`, `taktik.yaml` |
| **Taktik** | Photonentorpedos (Salven vorn/achtern, Vorrat), Phaser, Schilde mit Stärke und Nachladen, Treffer mit Flackern von Modell und Display, Gefechtsmodus | `taktik.yaml` |
| **Energie-Effekte** | Das Display folgt dem Energiezustand des Modells: Notstrom flackert und dimmt, kein Strom wird fast dunkel | `display_power.yaml` |
| **Präsenz** | Mit LD2410B: Display geht still an, wenn jemand kommt, und aus, wenn niemand mehr da ist | `praesenz.yaml` |
| **Musik-Pause ohne Präsenz** | Läuft Musik und ist niemand mehr da, fragt die Konsole nach „Musik-Pause nach“ (Std. 2 min) mit Countdown „NOCH DA?“ nach. Ohne Bestätigung verlässt sie die Wiedergabe (oder pausiert mit „Musik-Pause für die ganze Gruppe“ die Gruppe); kommt jemand zurück, tritt sie wieder der laufenden Gruppe bei bzw. die Gruppe spielt weiter. Antippen, Sprache oder Präsenz bestätigen; nur mit Präsenz-Automatik (Einschalten schaltet sie mit ein, ohne sie ist die Einstellung am Display ausgegraut) | `common/musik_praesenz.yaml`, `ui/ui_musik_rueckfrage.yaml` |
| **Ruhe (Nicht stören)** | Schalter und Zeitplan: keine Effekt-Töne, Display wacht bei Präsenz nicht auf, Mikrofon wahlweise stumm, „NICHT STÖREN“ auf dem Standby | `common/dnd.yaml`, `dnd.yaml` |
| **Mikrofon stumm** | Antippen der Kappe oben rechts (bzw. des Felds unter der Navigation) schaltet die Sprachsteuerung aus; stumm = rote Kappe mit Symbol | `ui/ui_1024x600.yaml` |
| **Akku** | Anzeige oben links; Akku-Sparmodus dimmt das Display im Akkubetrieb | `ui/ui_akku.yaml`, `akku_sparen.yaml` |
| **Info aus HA** | Beliebige Meldungen aus Automationen auf der Computer-Seite anzeigen | `ui/ui_1024x600.yaml` |
| **Einstellungen am Gerät** | Töne, Zeiten, Sprache, Startsequenz, Taktik und Diagnose direkt am Display | `einstellungen.yaml` + UI |

---

## Die Seiten

### Standby

![Standby](screens/standby.png)

Ruhebild mit dem Föderationswappen. Antippen öffnet CONN. Während das Haupt-Theme läuft, ist
Tippen gesperrt.

### CONN – Navigation

![CONN](screens/conn.png)

Die Startseite der Konsole. Kurs, Geschwindigkeit, Sektor und Sternzeit, darunter laufende
Zahlenkolonnen. Das Steuerkreuz ändert Kurs und Geschwindigkeit, die Mitte ist „ENGAGE“.
Bei Impulsstufen dimmt ENGAGE den Impulsantrieb, bei Warp löst es den Warpsprung aus.
Der Balken unten regelt die Display-Helligkeit. Unten rechts geht es zu TAKTIK, EINSTELLUNGEN steht
links in der Navigation.

### TAKTIK – Waffen und Schilde

![TAKTIK](screens/taktik.png)

Status von Schilden, Modulation, Torpedovorrat und Kurs. Tasten für Torpedo vorn / achtern, Phaser
und Schilde. Links die Anzeige der Salven, rechts die Flugbahn. Unten: Laden (Torpedos nachladen),
LICHT und ROTER ALARM.

### LICHT – Engineering

![LICHT](screens/licht.png)

Die Enterprise als Bauplan, jede Lichtgruppe als Taste mit Linie zur Stelle im Modell: Position,
Navigation, Fenster Untertasse, Beacons, Bussard, Warp, Impuls, Fenster Stardrive, Deflektor.
Eingeschaltete Gruppen leuchten hell. Der Balken unten regelt die Helligkeit der Fenster.

### COMM – Musik

![COMM](screens/comm.png)

Erscheint, solange Musik läuft oder pausiert ist, und auf Wunsch automatisch beim Start der Musik.
Titel und Interpret, das Albumcover von Music Assistant (oben rechts, blendet beim Liedwechsel über),
eine Pegelanzeige im Takt, Zurück / Play-Pause / Weiter / Stopp, der Zustand und die Lautstärke.
Über den Tasten eine Zeile mit Position (gold), Fortschrittsbalken und Länge (blau); ohne bekannte
Länge (z. B. Radio) bleibt sie aus. Das Feld unten links zeigt den Musikausgang, Antippen schaltet weiter.
Ohne Cover (Ansage, Stopp, Quelle ohne Music Assistant) bleibt der Rahmen leer und unsichtbar.

### COMPUTER – Sprache und Info

![COMPUTER](screens/computer.png)

Öffnet sich beim Aufwachwort. Links der Zustand (hört zu, verarbeitet, antwortet), rechts die Anfrage
und die Antwort von Assist. Dieselbe Seite zeigt Meldungen aus Home Assistant (Aktion `zeige_info`).

### TIMER

![TIMER](screens/timer.png)

Solange ein Timer läuft: der Timer mit der kürzesten Restzeit groß in der Mitte, mit Name, Ring
und Gesamtzeit. Bis zu drei weitere Timer stehen rechts daneben. Oben links zeigt jede Seite den
nächsten Timer klein an.

### ALARM

![ALARM](screens/alarm.png)

Roter Alarm: die ganze Konsole wird rot, das Bild pulsiert, der Alarmton läuft. Gelber Alarm, wenn
ein Timer abgelaufen ist; Antippen bestätigt. Von hier geht es direkt zur TAKTIK.

### HAUPTSCHIRM – Video

Öffnet sich von selbst, wenn ein Video startet (HA-Aktion `video_abspielen` oder Taste „Video-Test
abspielen“), und geht am Ende zur vorherigen Seite zurück. Das Bild bleibt im LCARS-Rahmen.

### EINSTELLUNGEN

Reiter links: Anzeige, Sprache, Taktik, Diagnose, Audio, Präsenz, Ruhe.

| Anzeige und Töne | Sprache, Timer und Start |
|---|---|
| ![Anzeige](screens/einst_0.png) | ![Sprache](screens/einst_1.png) |
| Bildschirm- und Tastentöne, Effekt-Lautstärke, Standby nach, Display aus nach, Medienseite bei Musik | Sprachsteuerung, Aufwachwort in HA, Wiederholungen des Timer-Alarms, Startsequenz beim Einschalten, Lichter mit Startsequenz, Überblendung Logo → Standby |

| Taktik | Diagnose |
|---|---|
| ![Taktik](screens/einst_2.png) | ![Diagnose](screens/einst_3.png) |
| Treffer löst Roten Alarm aus, Dauer des Treffer-Effekts | Log-Stufe, WLAN-Signal, IP-Adresse, Laufzeit, ESPHome-Version, freier Speicher, Präsenz. Neustart durch langes Drücken |

| Audio |
|---|
| ![Audio](screens/einst_4.png) |
| Musikausgang: **Intern / USB** (steckt ein USB-Dongle, läuft die Musik dort, sonst über die internen Lautsprecher) oder **Line-Out**. Der gewählte ist orange; gleiche Wirkung wie das Auswahlfeld „Musikausgang“ in HA. Effekte, Sprache und Alarm bleiben immer intern |

**Präsenz:** Präsenz-Automatik, Musik-Pause ohne Präsenz, Pause für die ganze Gruppe, Musik-Pause nach, Rückfrage-Dauer.

**Ruhe:** „Bitte nicht stören“ an/aus, Zeitplan mit Start- und Endzeit, Mikrofon bei DnD (bleibt an / stumm).

---

## Bedienung und Abläufe

**Seiten wechseln**
- Standby antippen → CONN.
- Das Feld unten rechts zeigt immer die nächste Seite: CONN → TAKTIK → LICHT → CONN …
- Links in der Spalte stehen drei Felder: unten immer **EINSTELLUNGEN**, darüber bis zu zwei, nur wenn
  etwas los ist: **COMPUTER** (Sprache oder Info), **TIMER** (Timer läuft), **COMM** (Musik läuft).
  Sind kurz alle drei aktiv, entfällt so lange TIMER. Die aktuelle Seite ist hell.
- COMM führt unten rechts zurück zu CONN.

**Display**
- 2 Minuten ohne Berührung → Standby (nicht, solange Musik läuft).
- 10 Minuten ohne Berührung → Display aus, mit Ton. Berührung → wieder an.
- Beide Zeiten sind in den Einstellungen änderbar.
- Mit Präsenz-Automatik: Wer kommt, sieht das Standby-Bild (ohne Ton). Ist niemand mehr da, geht das
  Display nach „Display aus nach“ aus.

**Musik**
- Startet Musik in Music Assistant, blendet die Konsole COMM ein (abschaltbar). 30 Sekunden nach
  dem Ende geht es zur vorherigen Seite zurück.
- Während Musik läuft, ist das Aufwachwort auf dem Gerät pausiert.
- Ist niemand mehr da, kommt nach „Musik-Pause nach“ die Rückfrage „NOCH DA?“ mit Countdown
  („Rückfrage-Dauer“, Std. 30 s). Irgendwo antippen oder sprechen = bestätigt. Schalter: „Musik pausiert ohne
  Präsenz“, „Musik-Pause für die ganze Gruppe“. Ist die Konsole das Hauptgerät der Gruppe, endet beim
  Verlassen die ganze Gruppe (siehe [bekannte Einschränkungen](bekannte-einschraenkungen.md)).

**Sprache**
- „Computer“ → Statusfeld oben in der Mitte und Seite COMPUTER → Frage stellen.
- Mikrofon stumm: Kappe oben rechts antippen (auf LICHT, TAKTIK, COMPUTER das Feld unter der
  Navigation). Stumm = rot. Beim Start blendet die Kappe zusammen mit dem Standby ein.
- Töne: Suchton beim Verarbeiten, Bestätigung ohne Antwort, Fehlerton.
- Ein klingelnder Timer lässt sich auch mit „Computer“ bestätigen.

**Startsequenz**
- Beim Einschalten (abschaltbar): TNG-Logo → Haupt-Theme mit Lichtsequenz → Standby.
- Alle Zeitpunkte der Sequenz sind in HA einstellbar (siehe Kopf von `startsequenz.yaml`).

**Gefecht**
- Roter Alarm per Taste, über die Alarmseite oder durch einen Torpedo ohne Alarm.
- Dann: Konsole rot, Schilde hoch, zufällige Treffer, bis der Alarm beendet wird.
- Treffer lassen Modell-Lichter und Display flackern; ohne Schilde länger.

---

## Home Assistant

Die Konsole erscheint als ESPHome-Gerät **Enterprise-D Konsole** (`enterprise-crowpanel`).

**Wichtige Entitäten**
- Media Player „Sound“ – Music Assistant findet ihn über Sendspin selbst
- Lichter und Auswahlen der Modell-Beleuchtung (Energie je Sektion, Fenster, Funktionslichter)
- Schalter und Zahlen der Einstellungen (dieselben wie am Display)
- Tasten: Roter Alarm, Haupt-Theme abspielen, Startsequenz abspielen, Lichtsequenz testen,
  Modell-Lichter aus, Timer stoppen
- Torpedos vorn / achtern (Salvengröße), Torpedovorrat, Schildstärke

**Aktionen** (in HA als `esphome.enterprise_crowpanel_<aktion>`)

| Aktion | Wirkung |
|---|---|
| `alarm_rot` / `alarm_beenden` | Roten Alarm ein- und ausschalten |
| `zeige_info` (`titel`, `inhalt`) / `info_schliessen` | Meldung auf der Seite COMPUTER zeigen bzw. schließen |
| `torpedo_salve` (`rampe`: `vorn`/`achtern`, `anzahl`: 0 = eingestellt) | Salve abfeuern |
| `torpedos_nachladen` | Vorrat wieder voll |
| `phaser` | Phaser abfeuern (Anzeige) |
| `treffer` | Treffer auslösen |
| `schilde_laden` | Schilde auf 100 % |
| `warpsprung` | Warpsprung mit Licht und Ton |
| `sound_abspielen` (`name`, z. B. `photon_torpedo`) | Effekt-Ton abspielen (Dateiname ohne `snd_` und `.mp3`) |
| `video_abspielen` (`datei`, z. B. `/video/test.mjpeg`; `wiederholen`) / `video_stoppen` | Video von der SD-Karte auf HAUPTSCHIRM |

Beispiel für eine Meldung:

```yaml
action: esphome.enterprise_crowpanel_zeige_info
data:
  titel: "Waschmaschine"
  inhalt: "Programm beendet."
```

---

## Aufbau der Dateien

```
esphome/
├── enterprise-control-panel.yaml      Gerät: CrowPanel 9" (bindet alles unten ein)
├── boards/crowpanel_p4_9.yaml         Board: Display, Touch, Audio, I²C, Pins
└── projects/enterprise/
    ├── ui/                            alles, was auf dem Display zu sehen ist:
    │   ├── ui_1024x600.yaml           Oberfläche: alle Seiten, Navigation, Anzeige-Skripte
    │   ├── cover_1024x600.yaml        Albumcover von Music Assistant auf COMM
    │   ├── video_1024x600.yaml        Seite HAUPTSCHIRM (Videos)
    │   ├── ui_audio_ausgang.yaml      EINSTELLUNGEN → AUDIO: Musikausgang-Tasten
    │   ├── ui_stationen.yaml          EINSTELLUNGEN → DIAGNOSE: ESP-NOW-Stationen
    │   └── ui_akku.yaml               Akku-Anzeige oben links
    ├── player.yaml                    Media Player, Mischer, Sendspin
    ├── sounds.yaml                    Effekt-Töne im Flash
    ├── sprache.yaml                   Aufwachwort und Assist
    ├── timer.yaml                     Timer aus der Sprachsteuerung
    ├── lights.yaml                    Logik der Modell-Beleuchtung
    ├── outputs_dummy.yaml             Ausgänge ohne Hardware (bis die PCA9685 verbaut sind)
    ├── outputs_pca9685.yaml           Ausgänge im Modell (2 × PCA9685)
    ├── startsequenz.yaml              Lichtsequenz zum Haupt-Theme
    ├── taktik.yaml                    Torpedos, Phaser, Schilde, Treffer
    ├── display_power.yaml             Display folgt dem Energiezustand
    ├── praesenz.yaml                  Präsenz-Automatik (LD2410B)
    ├── dnd.yaml                       Nicht stören (Zeitplan aus common/dnd.yaml)
    ├── akku_sparen.yaml               Display im Akkubetrieb dimmen
    ├── sd_karte.yaml                  microSD-Karte und Dateiseite /sd
    ├── sd_audio.yaml                  Haupt-Theme von der SD-Karte
    ├── video.yaml                     Videos von der SD-Karte
    ├── sd_bilder.yaml                 TNG-Logo, Wappen und Bauplan von der SD-Karte (/img/)
    ├── einstellungen.yaml             Einstellungen der Konsole
    ├── audio_usb_media.yaml           Musikausgang: USB-Dongle (z. B. Jabra Link → Headset)
    ├── audio_line_out.yaml            Musikausgang: Line-Out über PCM5102A an J7
    ├── audio_pegel.yaml               Pegelanzeige auf COMM
    ├── fonts/  img/                   Schrift Antonio, Alarmgrafik (Logo, Wappen, Bauplan: SD-Karte)
    └── audio/                         Sounds – nur lokal, nicht im Repo
```

Entwickelt und getestet wird nur noch auf dem CrowPanel. Die frühere Box3-Testkonsole (320 × 240)
ist entfernt (20.12.2026).

---

## Installation

1. Inhalt von `esphome/` 1:1 nach `/config/esphome/` kopieren. `secrets.yaml` bleibt dort und kommt nie ins Repo.
2. Die Sounds nach `/config/esphome/projects/enterprise/audio/` legen. Gebraucht werden unter anderem:
   `main_theme.mp3`, `enterprise_warping_out.mp3`, `photon_torpedo.mp3`, `timer_alarm.mp3`, die
   Tastentöne `bridge_button_1–4`, `computer_beep_1`, `viewscreen_on/off`, `scrsearch`, `input_ok_3`,
   `input_failed` (vollständig in `sounds.yaml` und in den Köpfen der anderen Pakete).
3. Haupt-Theme auf die SD-Karte: `/audio/main_theme.mp3` (Kartenleser oder Dateiseite `http://<gerät>/sd`).
   Videos nach `/video/` (Format siehe FAQ).
   Grafiken nach `/img/` (PNG, andere Größen werden umgerechnet): `tng_logo.png` 695 × 258, `standby_wappen.png` 418 × 305,
   `ent_blueprint_quer.png` und `ent_blueprint_quer_r.png` je 420 × 300, `alarm_rahmen_breit.png` 700 × 373. Fehlt eine, bleibt die Stelle leer
   und das Log nennt die Datei (`sd_bilder.yaml`).
4. In ESPHome `enterprise-control-panel.yaml` bauen und flashen. Zurzeit mit **ESPHome dev**, weil die
   Pegelanzeige auf COMM ESPHome-PR #23803 braucht (siehe [`docs/esphome-prs.md`](../esphome-prs.md)).
5. In Home Assistant das Gerät hinzufügen. Music Assistant findet den Player über Sendspin von selbst.
6. Für die Sprache in HA eine Assist-Pipeline wählen. Für das Aufwachwort in HA zusätzlich
   openWakeWord mit einem „Computer“-Modell.

## Bekannte Einschränkungen

Siehe [bekannte-einschraenkungen.md](bekannte-einschraenkungen.md) (z. B. Line-Out im Akkubetrieb).

---

## In Arbeit (offene PRs)

Noch nicht in `main`, also noch nicht Teil der Beschreibung oben:

| PR | Was sich ändert |
|---|---|
| #46 | Aufwachwort reagiert nicht auf die eigenen Ansagen (wartet auf ESPHome-PR #24359) |

---

## FAQ

**Die Konsole taucht in Music Assistant nicht auf.**
Music Assistant findet sie über Sendspin von selbst, ohne den HA-Provider. Beide müssen im selben Netz sein
(mDNS). Im Log der Konsole steht beim Verbinden eine Zeile von `sendspin`. Hilft ein Neustart der Konsole
nicht, Music Assistant neu starten.

**In einer Gruppe läuft die Konsole leicht versetzt zu anderen Playern.**
In Music Assistant in den Einstellungen des Players „Static playback delay (ms)“ anpassen. Im Log der
Konsole steht der geladene Wert („Loaded output delay“).

**Ich höre keine Tastentöne oder Effekte.**
Nacheinander prüfen: Läuft gerade Musik (dann schweigen die Effekte, siehe „Effekt-Töne bei Musik“)?
„Bitte nicht stören“ an (auch per Zeitplan)? „Bildschirm-Töne“ bzw. „Tastentöne“ in den
Einstellungen aus? Effekt-Lautstärke auf 0? Fehlen die Sound-Dateien (siehe nächste Frage)?

**Nach dem Kopieren nach `/config/esphome` fehlen Sounds oder Bilder.**
Die Sounds liegen nur lokal, nicht im Repo. Beim Übernehmen deshalb Ordner zusammenführen, nicht ersetzen:
wer `projects/enterprise/` komplett austauscht, löscht `audio/`. Beim Bauen ohne Dateien ersetzt die CI
fehlende Dateien durch Platzhalter, auf dem Gerät fehlen sie dann.

**Das Haupt-Theme beim Start bleibt still.**
Es kommt von der SD-Karte: `/audio/main_theme.mp3`. Fehlt die Datei oder die Karte, steht im Log
„'main_theme' not found“.

**Wie bekomme ich ein Video auf den Hauptschirm?**
Als MJPEG in 704 × 396 mit 24 fps auf die Karte nach `/video/`, z. B.:
`ffmpeg -i film.mp4 -vf "scale=704:396:force_original_aspect_ratio=decrease,pad=704:396:(ow-iw)/2:(oh-ih)/2,fps=24" -q:v 5 -an -f mjpeg film.mjpeg`
Dann HA-Aktion `esphome.enterprise_crowpanel_video_abspielen` mit `datei: /video/film.mjpeg`.
Größere Bilder schafft die Karte (1 Leitung, 10 MHz) nicht flüssig. Ton gibt es noch nicht.

**„Computer“ wird während der Musik nicht erkannt.**
So gewollt: Solange Musik läuft, ist das Aufwachwort auf dem Gerät pausiert. Abschalten mit „Aufwachwort bei
Musik pausieren“. Mit „Aufwachwort in HA“ erkennt Home Assistant das Wort (openWakeWord), dann sendet die
Konsole aber dauernd Audio.

**Die rote Kappe oben rechts – was bedeutet die?**
Das Mikrofon ist stumm, die Sprachsteuerung aus. Antippen schaltet sie wieder ein.

**Das Display geht nicht in den Standby bzw. nicht aus.**
Musik, ein Alarm oder ein laufendes Video halten es an. Mit Präsenz-Automatik zählt außerdem, ob jemand da ist.

**Das Display geht nicht an, wenn ich komme.**
Präsenz-Automatik aus, oder „Bitte nicht stören“ ist an (dann weckt nur Antippen).

**Kann ich Musik über Bluetooth-Kopfhörer hören?**
Nur über einen USB-Dongle, der selbst koppelt und sich als USB-Soundkarte meldet (z. B. Jabra Link), an einem
USB-Hub mit Netzteil. P4 und C6 können kein Bluetooth Classic. Siehe Musikausgang in EINSTELLUNGEN → AUDIO.

**Beim Bauen bricht ESPHome mit „Killed signal terminated program cc1plus“ ab.**
Dem Rechner ist beim Kompilieren der Speicher ausgegangen. Nicht zwei Geräte gleichzeitig bauen, in der
ESPHome-App `compile_process_limit` auf 1 stellen und neu starten. Ein zweiter Versuch macht dort weiter, wo
der erste aufgehört hat.

**Warum braucht die Konsole ESPHome dev?**
Für die Pegelanzeige auf COMM (ESPHome-PR #23803). Sobald der PR in einer Version ist, reicht die normale
Version. Den Stand aller genutzten ESPHome-PRs führt [`docs/esphome-prs.md`](../esphome-prs.md).
