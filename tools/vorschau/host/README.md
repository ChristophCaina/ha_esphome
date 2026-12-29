# Vorschaubilder mit echtem LVGL (#93)

Statt LVGL nachzuahmen (`../lvgl_vorschau.py`), zeichnet hier ESPHome selbst: eine Konfiguration für die
Plattform `host` mit dem Display `snapshot` speichert jede Szene als Bild. So stimmen Schriften, Bögen,
Verläufe und Symbole genau mit dem Gerät überein.

| Datei | Zweck |
|---|---|
| `twotw.py` | erzeugt aus `esphome/projects/twotw/ui.yaml` die Vorschau-Konfiguration (`amoled` 466 × 466 oder `box3` 320 × 240) |
| `components/vorschau_player/` | Media Player ohne Ton als Platzhalter für `twotw_audio` / `sendspin_group` |
| `orbit.py` | erzeugt aus `esphome/projects/orbit/` die Vorschau des Orbit (480 × 480): Startseite und alle Zustände von Luna |
| `beispiel_cover.png` | Beispiel-Cover statt des Sendspin-Covers |

Was es auf `host` nicht gibt, wird ersetzt: Display/Touch, Cover von Music Assistant, Media Player, Sensoren,
Sprache, Zeit. Tasten- und Regler-Aktionen fallen weg. Szenen: Ruhe (Uhr), Musik, Zuhören.

Der Workflow `.github/workflows/vorschau.yml` läuft bei PRs, die die TWOTW-Oberfläche ändern, legt die Bilder in
den Branch `vorschau` unter `pr<N>/` und schreibt einen Kommentar mit allen Bildern in den PR. Von Hand:
Actions-Tab → „Vorschau“ → „Run workflow“.

Lokal (braucht Zugriff auf die PlatformIO-Pakete):

```
python3 tools/vorschau/host/twotw.py amoled > esphome/vorschau_twotw_amoled.yaml
esphome compile esphome/vorschau_twotw_amoled.yaml
esphome/.esphome/build/vorschau-twotw-amoled/.pioenvs/vorschau-twotw-amoled/program
```

Die Bilder liegen danach in `esphome/.esphome/snapshots/vorschau-twotw-amoled/`.

Nächster Schritt: die Konsole (viele Seiten, Bilder/Schriften nur lokal → Platzhalter wie in der CI).
