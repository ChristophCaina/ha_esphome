# Enterprise-Konsole: Dateien, die du selbst brauchst

Sounds, Grafiken und Videos mit Star-Trek-Inhalten liegen **nicht** im Repo. Du legst sie selbst an,
entweder neben die YAML-Dateien (sie werden in die Firmware gebaut) oder auf die SD-Karte
(sie werden zur Laufzeit gelesen). Fehlt eine Datei, setzt die CI beim Prüfen einen Platzhalter ein;
auf dem Gerät fehlt dann der Ton oder das Bild.

Pfade im Repo sind relativ zu `esphome/`. `${snd}` ist `projects/enterprise/audio`.

## In die Firmware gebaut

### Sounds (`projects/enterprise/audio/`, MP3)

In der Konsole eingebunden:

| Datei | ID | Wo eingebunden | Hinweis |
|---|---|---|---|
| `bridge_button_1.mp3` … `bridge_button_4.mp3` | `snd_bridge_button_1` … `_4` | `ui/ui_1024x600.yaml` | Tasten |
| `computer_beep_1.mp3` | `snd_computer_beep_1` | `ui/ui_1024x600.yaml` | |
| `viewscreen_on.mp3`, `viewscreen_off.mp3` | `snd_viewscreen_on`, `_off` | `ui/ui_1024x600.yaml` | Display an/aus |
| `red_alert.mp3` | `snd_red_alert` | `ui/ui_1024x600.yaml` | |
| `scrsearch.mp3` | `snd_scrsearch` | `sprache.yaml` | Computer arbeitet (nach dem Sprechen, bis zur Antwort) |
| `input_ok_3_clean.mp3` | `snd_input_ok_3` | `sprache.yaml` | Befehl ausgeführt / Timer bestätigt |
| `input_failed_clean.mp3` | `snd_input_failed` | `sprache.yaml` | Fehler / nicht verstanden |
| `timer_alarm.mp3` | `snd_timer_alarm` | `timer.yaml` | Timer abgelaufen |
| `enterprise_warping_out.mp3` | `snd_enterprise_warping_out` | `enterprise_control_panel.yaml` | Warpsprung (`lights.yaml`) |
| `photon_torpedo.mp3` | `snd_photon_torpedo` | `taktik.yaml` | Torpedo |

Nur in `sounds.yaml`, die die Konsole derzeit **nicht** einbindet (siehe „Unstimmigkeiten“):
`communicator_beep`, `computer_beep_2`, `computer_beep_3`, `computer_sounds`, `enterprise_button_scan_noise`,
`enterprise_cabin_doorbell`, `enterprise_comm_hail`, `enterprise_door`, `gavel_bell_from_judge_q`, `probe_beep`,
`transporter_ambience` (jeweils `.mp3`, ID mit `snd_` davor). Die Konsole spielt keinen davon ab; nur die Tasten
in `sounds.yaml` selbst nutzen sie.

Kurze Töne, Mono reicht. Jede Datei kostet Flash.

### Grafiken (`projects/enterprise/img/`)

| Datei | ID | Format im Code | Größe | Wofür | Im Repo |
|---|---|---|---|---|---|
| `tng_logo.svg` | `img_logo` | RGB565 mit Alpha | wird auf 700 × 400 skaliert | Startbild | nein |
| `standby_wappen.png` | `img_wappen` | RGB565 | wie gespeichert | Standby-Bild | nein |
| `ent_blueprint_quer.png` | `img_blueprint` | Graustufen mit Alpha | wie gespeichert | Schiff auf LICHT | nein |
| `ent_blueprint_quer_r.png` | `img_schiff_r` | Graustufen mit Alpha | wie gespeichert | Schiff auf TAKTIK | nein |
| `alarm_rahmen.png` | `img_alarm` | Graustufen mit Alpha | wie gespeichert | Alarm-Rahmen | ja (eigene Zeichnung) |

Graustufen mit Alpha speichert nur die Deckkraft (1 Byte pro Pixel); die Farbe kommt aus dem Code.

### Schriften

Keine eigenen Dateien nötig: Antonio kommt von Google Fonts (`gfonts://`), die Pfeile aus
Material Design Icons (Download beim Bauen).

## Auf der SD-Karte

| Pfad auf der Karte | Wo eingebunden | Wofür | Format |
|---|---|---|---|
| `/audio/main_theme.mp3` | `sd_audio.yaml` | Main Theme beim Start | MP3, ca. 1,6 MB |
| `/video/*.mjpeg` | `video.yaml` | HAUPTSCHIRM | MJPEG, höchstens 704 × 396, 24 fps |

Videos umwandeln:

```
ffmpeg -i film.mp4 -vf "scale=704:396:force_original_aspect_ratio=decrease,pad=704:396:(ow-iw)/2:(oh-ih)/2,fps=24" -q:v 5 -an -f mjpeg film.mjpeg
```

Hochladen geht über die Dateiseite der Konsole (`http://<gerät>/sd/`).

## Unstimmigkeiten (Stand 22.12., offen in #81)

1. **`sounds.yaml` ist nicht eingebunden.** Die Töne, die die Konsole wirklich abspielt, stehen verstreut in der
   Oberfläche, `sprache.yaml`, `timer.yaml`, `taktik.yaml` und der Gerätedatei. Die 11 Töne, die nur in `sounds.yaml`
   stehen, nutzt die Konsole nicht (`sounds.yaml` stammt aus der Box3-Testkonsole).
2. **ID und Dateiname passen nicht zusammen:** `snd_input_ok_3` → `input_ok_3_clean.mp3`,
   `snd_input_failed` → `input_failed_clean.mp3`. Sonst gilt überall „ID = `snd_` + Dateiname“.
3. **`snd_power_failure`** steht nur in einem Kommentar (`display_power.yaml`); eine Datei dazu gibt es nicht.
4. **`projects/enterprise/fonts/`** ist leer (nur `placeholder.txt`); alle Schriften kommen aus dem Netz.
5. Die Töne sind auf sechs Dateien verteilt (`ui/ui_1024x600.yaml`, `sprache.yaml`, `timer.yaml`, `taktik.yaml`,
   `enterprise_control_panel.yaml`, dazu das ungenutzte `sounds.yaml`).
