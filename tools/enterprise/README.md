# Enterprise – Werkzeuge

Python-Skripte, die Dateien für die Konsole erzeugen. Aufruf aus dem Repo-Stamm.

| Skript | Erzeugt | Aufruf |
|---|---|---|
| `make_lcars_bg.py` | LCARS-Hintergründe für Box3 (320×240), Freenove (480×320) je normal + Alarm, → `esphome/projects/enterprise/img/` (1024×600 nicht mehr: dort zeichnet LVGL selbst) | `python3 tools/enterprise/make_lcars_bg.py` (braucht Pillow) |
| `make_dashboard.py` | HA-Dashboards (Kacheln, LCARdS, LCARdS-Strategien) → `HomeAssistant/enterprise/dashboard/` | `python3 tools/enterprise/make_dashboard.py [entity-prefix] [esphome-name]` |
| `make_parts.py` | Druckteile (STL) → `enterprise/hardware/stl/` *(kommt mit Branch feature/enterprise-hardware)* | `python3 tools/enterprise/make_parts.py` (braucht manifold3d, trimesh) |
| `display_halter/display_halter.py` + `leiste_3mf.py` | Display-Halter CrowPanel 9" (Träger, Blende, Schriftleiste, Bohrlehre, Schablone, 3MF) → `hardware/projects/enterprise/stl/display_halter/` | `python3 tools/enterprise/display_halter/display_halter.py`, danach `leiste_3mf.py` (braucht manifold3d, trimesh, shapely, matplotlib) |
| `make_wakeword_notebook.py` | Colab-Notebook fürs Aufwachwort → `enterprise/wakeword/` *(kommt mit Branch feature/wakeword-de)* | `python3 tools/enterprise/make_wakeword_notebook.py` |

Vorschaubilder liegen in `enterprise/img/preview/` (nur zur Ansicht, werden nicht eingebunden).

`archived/make_ui_1024.py`: erzeugte die alte 1024er-Oberfläche aus der 480er-UI (ersetzt durch die von Hand gebaute, LVGL-gezeichnete `esphome/projects/enterprise/ui_1024x600.yaml`).
