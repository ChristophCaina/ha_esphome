#!/usr/bin/env python3
"""Erzeugt die Vorschau-Konfiguration für das LCARS-Wandpanel (Plattform host, Display snapshot).

Nimmt projects/wandpanel/ui.yaml als Grundlage. Auf host gibt es weder Touch noch Hintergrundlicht,
darum fallen Touch, on_idle und das interval weg; Uhr, Datum und Status setzt die Szene selbst.

Aufruf (aus dem Repo-Stamm):  python3 tools/vorschau/host/wandpanel.py > esphome/vorschau_wandpanel.yaml
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from twotw import ESPHOME, Lader, Schreiber, ohne_aktionen  # noqa: E402


def main() -> None:
    ui = yaml.load((ESPHOME / "projects/wandpanel/ui.yaml").read_text(), Lader)
    lvgl = ohne_aktionen(dict(ui["lvgl"]))
    lvgl["displays"] = ["bild"]
    lvgl.pop("touchscreens", None)
    lvgl.pop("on_idle", None)
    szene = [
        {"delay": "2s"},
        {"lvgl.label.update": {"id": "uhr", "text": "16:42"}},
        {"lvgl.label.update": {"id": "datum", "text": "DO 24.12.2026"}},
        {"delay": "700ms"},
        {"snapshot.take": {"id": "bild", "filename": "wandpanel_start.bmp"}},
        {"delay": "300ms"},
        {"lambda": "exit(0);"},
    ]
    konfig = {
        "substitutions": dict(ui["substitutions"]),
        "esphome": {"name": "vorschau-wandpanel", "on_boot": {"priority": -100, "then": szene}},
        "host": {},
        "logger": {"level": "INFO"},
        "display": [{"platform": "snapshot", "id": "bild", "dimensions": "172x640",
                     "auto_clear_enabled": False, "update_interval": "never"}],
        "font": ui["font"],
        "lvgl": lvgl,
    }
    sys.stdout.write(yaml.dump(konfig, Dumper=Schreiber, allow_unicode=True, sort_keys=False, width=120))


if __name__ == "__main__":
    main()
