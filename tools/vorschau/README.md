# LVGL-Vorschau

Zeichnet eine LVGL-Seite aus der Geräte-YAML als PNG nach – ohne Gerät und ohne Kompilieren.
Gedacht für Vorschaubilder in PRs, die die Oberfläche ändern.

```bash
python tools/vorschau/lvgl_vorschau.py esphome/enterprise-control-panel.yaml page_comm vorschau.png \
  --secrets meine_dummy_secrets.yaml \
  --zeige med_cover_rahmen --bild cover_bild=beispiel.png \
  --text med_title="TITEL – INTERPRET" --text med_state=WIEDERGABE --text med_sig_0=60 \
  --schrift Antonio=Antonio.ttf --schrift materialdesign=materialdesignicons-webfont.ttf
```

- lädt die Konfiguration wie ESPHome (Pakete, Substitutionen, `!extend`)
- zeichnet `obj`, `button`, `label`, `bar`/`slider`, `image`, `line` mit Position, Ausrichtung, Rundung, Rand, Stilen
- `--zeige`: versteckte Widgets anzeigen · `--text`: Beispieltext oder Balkenwert · `--bild`: Bild für eine Bild-ID
- fehlt die Icon-Schrift, werden Play/Pause/Weiter/Zurück/Stopp als einfache Formen gezeichnet
- Näherung: keine Themes, Animationen, Schatten; Schrift-Abstände leicht anders als auf dem Gerät

Die Bilder für PRs liegen im Branch `vorschau` (`pr<Nummer>/<seite>.png`) und werden in der
PR-Beschreibung über `https://raw.githubusercontent.com/ChristophCaina/ha_esphome/vorschau/...` eingebunden.
Der Branch `vorschau` wird nie gemergt.
