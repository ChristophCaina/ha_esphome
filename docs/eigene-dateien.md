# Enterprise-Konsole: Dateien, die du selbst brauchst

Sounds, Grafiken und Videos mit Star-Trek-Inhalten liegen **nicht** im Repo. Du legst sie selbst auf die
**SD-Karte** der Konsole. Die Konsole liest sie beim Start (Bilder, Töne) bzw. beim Abspielen (Videos).
Fehlt eine Datei, steht das im Log; das Bild bleibt leer bzw. der Ton still.

Hochladen geht über die Dateiseite der Konsole: `http://<gerät>/sd/` (Anmeldung wie in `secrets.yaml`).

## Auf die SD-Karte

### Grafiken (`/img/`, PNG)

Geladen von `projects/enterprise/sd_bilder.yaml`, sobald das WLAN verbunden ist.

| Datei | ID | Größe (wird darauf skaliert) | Format im Code | Wofür |
|---|---|---|---|---|
| `/img/tng_logo.png` | `img_logo` | 695 × 258 | RGB565 mit Transparenz | Startbild |
| `/img/standby_wappen.png` | `img_wappen` | 418 × 305 | RGB565 | Standby-Bild |
| `/img/ent_blueprint_quer.png` | `img_blueprint` | 420 × 300 | Graustufen mit Transparenz | Schiff auf LICHT |
| `/img/ent_blueprint_quer_r.png` | `img_schiff_r` | 420 × 300 | Graustufen mit Transparenz | Schiff auf TAKTIK |
| `/img/alarm_rahmen_breit.png` | `img_alarm` | 700 × 413 | Graustufen | Alarm-Rahmen (eigene Zeichnung, liegt auch im Repo unter `projects/enterprise/img/`) |

Graustufen speichern nur die Helligkeit bzw. Deckkraft; die Farbe kommt aus dem Code.

### Töne (`/audio/`, MP3)

Geladen von `projects/enterprise/sd_audio.yaml`: alle Dateien werden nach dem Start einmal in den PSRAM gelesen,
beim Abspielen wird die Karte nicht mehr gelesen.

| Datei | Wofür |
|---|---|
| `/audio/main_theme.mp3` | Main Theme beim Start (ca. 1,6 MB) |
| `/audio/efx/bridge_button_1.mp3` … `bridge_button_4.mp3` | Tasten |
| `/audio/efx/computer_beep_1.mp3` | Tasten |
| `/audio/efx/viewscreen_on.mp3`, `viewscreen_off.mp3` | Display an/aus |
| `/audio/efx/red_alert.mp3` | Roter Alarm |
| `/audio/efx/photon_torpedo.mp3` | Torpedo |
| `/audio/efx/timer_alarm.mp3` | Timer abgelaufen |
| `/audio/efx/scrsearch.mp3` | Computer arbeitet (nach dem Sprechen, bis zur Antwort) |
| `/audio/efx/input_ok_3_clean.mp3` | Befehl ausgeführt / Timer bestätigt |
| `/audio/efx/input_failed_clean.mp3` | Fehler / nicht verstanden |

Kurze Töne, Mono reicht. Höchstens 16 Dateien je Quelle.

### Videos (`/video/`, MJPEG)

Abgespielt von `projects/enterprise/video.yaml` auf der Seite HAUPTSCHIRM.
Höchstens 704 × 396, 24 fps; `/video/test.mjpeg` spielt die Taste „Video-Test abspielen“.

```
ffmpeg -i film.mp4 -vf "scale=704:396:force_original_aspect_ratio=decrease,pad=704:396:(ow-iw)/2:(oh-ih)/2,fps=24" -q:v 5 -an -f mjpeg film.mjpeg
```

## Noch in der Firmware (neben den YAML-Dateien)

Diese Töne werden noch beim Bauen aus `projects/enterprise/audio/` in die Firmware gelegt:

| Datei | ID | Wo eingebunden | Hinweis |
|---|---|---|---|
| `enterprise_warping_out.mp3` | `snd_enterprise_warping_out` | `enterprise-control-panel.yaml` | Warpsprung (`lights.yaml`); noch nicht auf der Karte |
| die Effekt-Töne von oben (`bridge_button_1.mp3` usw.) | `snd_…` | `common/toene.yaml`, `ui/ui_1024x600.yaml`, `sprache.yaml`, `timer.yaml`, `taktik.yaml` | Ersatz, solange die Datei auf der Karte fehlt (von der Karte steht im Log „Ton: … (SD)“) |

Fehlt eine dieser Dateien beim Bauen, setzt die CI einen stillen Platzhalter ein.

Schriften brauchen keine eigenen Dateien: Antonio kommt von Google Fonts (`gfonts://`), die Symbole aus
Material Design Icons (Download beim Bauen).

## Offen

1. **Warpsprung** (`enterprise_warping_out.mp3`) liegt nur in der Firmware, nicht auf der Karte.
2. **Effekt-Töne doppelt**: sie stehen auf der Karte und als Ersatz in der Firmware. Sobald die Karte bei allen
   sicher läuft, kann der Ersatz raus (spart Flash).
3. **`sounds.yaml`** ist nicht eingebunden (stammt aus der Box3-Testkonsole); 11 Töne darin nutzt die Konsole nicht.
4. **`snd_power_down`, `snd_hit`** (`display_power.yaml`) haben noch keinen Ton.
5. **`projects/enterprise/fonts/`** ist leer (nur `placeholder.txt`).
