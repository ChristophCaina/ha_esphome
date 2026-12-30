# Enterprise – Werkzeuge

Python-Skripte, die Dateien für die Konsole erzeugen. Aufruf aus dem Repo-Stamm.

| Skript | Erzeugt | Aufruf |
|---|---|---|
| `make_dashboard.py` | HA-Dashboards (Kacheln, LCARdS, LCARdS-Strategien) → `HomeAssistant/enterprise/dashboard/` | `python3 tools/enterprise/make_dashboard.py [entity-prefix] [esphome-name]` |
| `display_halter/display_halter.py` + `leiste_3mf.py` | Display-Halter CrowPanel 9" (Träger, Blende, Schriftleiste, Bohrlehre, Schablone, 3MF) → `hardware/projects/enterprise/stl/display_halter/` | `python3 tools/enterprise/display_halter/display_halter.py`, danach `leiste_3mf.py` (braucht manifold3d, trimesh, shapely, matplotlib) |

Vorschau-Bilder der aktuellen Oberfläche erzeugt `tools/vorschau/lvgl_vorschau.py`.
