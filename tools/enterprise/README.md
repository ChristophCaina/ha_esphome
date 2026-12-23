# Enterprise – Werkzeuge

Python-Skripte, die Dateien für die Konsole erzeugen. Aufruf aus dem Repo-Stamm.

| Skript | Erzeugt | Aufruf |
|---|---|---|
| `make_dashboard.py` | HA-Dashboards (Kacheln, LCARdS, LCARdS-Strategien) → `HomeAssistant/enterprise/dashboard/` | `python3 tools/enterprise/make_dashboard.py [entity-prefix] [esphome-name]` |

Vorschau-Bilder der aktuellen Oberfläche erzeugt `tools/vorschau/lvgl_vorschau.py`.
