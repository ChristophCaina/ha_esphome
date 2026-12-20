# Enterprise-D – LCARS-Konsole (CrowPanel 9")

Die Konsole im Fuß des Fanhome-Modells der USS Enterprise NCC-1701-D. Sie steuert die
Beleuchtung des Modells, spielt Musik und Effekte, hört auf „Computer“ und zeigt alles im
LCARS-Stil aus „The Next Generation“.

Gerätedatei: [`esphome/enterprise_control_panel.yaml`](../../esphome/enterprise_control_panel.yaml)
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

---

## Hardware

| Teil | Aufgabe |
|---|---|
| **Elecrow CrowPanel Advanced 9" (ESP32-P4)** | 1024 × 600 IPS-Display mit Touch, 16 MB Flash, PSRAM, I²S-Verstärker für zwei Lautsprecher, PDM-Mikrofon |
| ESP32-C6 (auf dem Board) | WLAN 6 und Bluetooth für den P4 (`esp32_hosted`), dient auch als Bluetooth-Proxy für HA |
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
| **Musik** | Music-Assistant-Player über Sendspin (wie der Voice PE): Titel, Interpret, Albumcover, Vor/Zurück/Pause, Lautstärke, Pegelanzeige im Takt. Effekte senken die Musik kurz ab | `player.yaml`, `ui/cover_1024x600.yaml`, `audio_pegel.yaml` |
| **Musikausgang** | Intern / USB (automatisch: Dongle steckt → USB, sonst Lautsprecher) oder Line-Out; wählbar in HA und am Display (EINSTELLUNGEN → AUDIO). Nur die Musik wechselt, Effekte und Sprache bleiben intern | `audio_usb_media.yaml`, `audio_line_out.yaml`, `ui/ui_audio_ausgang.yaml` |
| **Effekt-Töne** | Tastentöne, Seitenwechsel, Display an/aus, Alarm, Torpedo, Warpsprung – alles lokal im Flash | `sounds.yaml` |
| **Sprachsteuerung** | Aufwachwort „Computer“ auf dem Gerät (microWakeWord) oder in HA, dann Home-Assistant-Assist. Frage und Antwort erscheinen auf der Computer-Seite | `sprache.yaml` |
| **Timer** | „Computer, stelle einen Timer auf 5 Minuten“: Anzeige oben links auf jeder Seite, gelber Alarm und Ton am Ende | `timer.yaml` |
| **Alarm** | Roter Alarm (Konsole rot, Schilde hoch, Alarmton), gelber Alarm für Timer | `ui/ui_1024x600.yaml`, `taktik.yaml` |
| **Taktik** | Photonentorpedos (Salven vorn/achtern, Vorrat), Phaser, Schilde mit Stärke und Nachladen, Treffer mit Flackern von Modell und Display, Gefechtsmodus | `taktik.yaml` |
| **Energie-Effekte** | Das Display folgt dem Energiezustand des Modells: Notstrom flackert und dimmt, kein Strom wird fast dunkel | `display_power.yaml` |
| **Präsenz** | Mit LD2410B: Display geht still an, wenn jemand kommt, und aus, wenn niemand mehr da ist | `praesenz.yaml` |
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
Der Balken unten regelt die Display-Helligkeit. Unten geht es zu EINSTELLUNGEN und TAKTIK.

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

### EINSTELLUNGEN

Reiter links: Anzeige, Sprache, Taktik, Diagnose, Audio, Ruhe.

| Anzeige und Töne | Sprache, Timer und Start |
|---|---|
| ![Anzeige](screens/einst_0.png) | ![Sprache](screens/einst_1.png) |
| Bildschirm- und Tastentöne, Standby nach, Display aus nach, Medienseite bei Musik, Präsenz-Automatik | Sprachsteuerung, Aufwachwort in HA, Wiederholungen des Timer-Alarms, Startsequenz beim Einschalten, Lichter mit Startsequenz, Überblendung Logo → Standby |

| Taktik | Diagnose |
|---|---|
| ![Taktik](screens/einst_2.png) | ![Diagnose](screens/einst_3.png) |
| Treffer löst Roten Alarm aus, Dauer des Treffer-Effekts | Log-Stufe, WLAN-Signal, IP-Adresse, Laufzeit, ESPHome-Version, freier Speicher, Präsenz. Neustart durch langes Drücken |

| Audio |
|---|
| ![Audio](screens/einst_4.png) |
| Musikausgang: **Intern / USB** (steckt ein USB-Dongle, läuft die Musik dort, sonst über die internen Lautsprecher) oder **Line-Out**. Der gewählte ist orange; gleiche Wirkung wie das Auswahlfeld „Musikausgang“ in HA. Effekte, Sprache und Alarm bleiben immer intern |

---

## Bedienung und Abläufe

**Seiten wechseln**
- Standby antippen → CONN.
- Das Feld unten rechts zeigt immer die nächste Seite: CONN → TAKTIK → LICHT → CONN …
- Links in der Spalte erscheinen bis zu drei zusätzliche Felder, nur wenn etwas los ist:
  **COMPUTER** (Sprache oder Info), **TIMER** (Timer läuft), **COMM** (Musik läuft). Die aktuelle
  Seite ist hell.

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

**Sprache**
- „Computer“ → Statusfeld oben in der Mitte und Seite COMPUTER → Frage stellen.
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
├── enterprise_control_panel.yaml      Gerät: CrowPanel 9" (bindet alles unten ein)
├── boards/crowpanel_p4_9.yaml         Board: Display, Touch, Audio, I²C, Pins
└── projects/enterprise/
    ├── ui/                            alles, was auf dem Display zu sehen ist:
    │   ├── ui_1024x600.yaml           Oberfläche: alle Seiten, Navigation, Anzeige-Skripte
    │   ├── cover_1024x600.yaml        Albumcover von Music Assistant auf COMM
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
    ├── einstellungen.yaml             Einstellungen der Konsole
    ├── audio_usb_media.yaml           Musikausgang: USB-Dongle (z. B. Jabra Link → Headset)
    ├── audio_line_out.yaml            Musikausgang: Line-Out über PCM5102A an J7
    ├── audio_pegel.yaml               Pegelanzeige auf COMM
    ├── fonts/  img/                   Schrift Antonio, Wappen, TNG-Logo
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
3. In ESPHome `enterprise_control_panel.yaml` bauen und flashen (ESPHome ≥ 2026.12).
4. In Home Assistant das Gerät hinzufügen. Music Assistant findet den Player über Sendspin von selbst.
5. Für die Sprache in HA eine Assist-Pipeline wählen. Für das Aufwachwort in HA zusätzlich
   openWakeWord mit einem „Computer“-Modell.

## Bekannte Einschränkungen

Siehe [bekannte-einschraenkungen.md](bekannte-einschraenkungen.md) (z. B. Line-Out im Akkubetrieb).
