#!/usr/bin/env python3
"""Erzeugt die Vorschau-Konfiguration für den Orbit (Plattform host, Display snapshot).

Nimmt projects/orbit/ui.yaml (Startseite), den Wecker-Hinweis aus projects/orbit/wecker.yaml und Luna aus
projects/orbit/luna.yaml. Auf host gibt es weder Touch noch Drehrad, darum fallen Touch und Tasten-Aktionen weg;
Uhr, Datum und Wecker setzt die Szene selbst. Danach wird jeder Zustand von Luna einmal gezeigt.

Aufruf (aus dem Repo-Stamm):  python3 tools/vorschau/host/orbit.py > esphome/vorschau_orbit.yaml
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from twotw import ESPHOME, Lader, Schreiber, ohne_aktionen  # noqa: E402

ZUSTAENDE = ["zuhoeren", "denken", "sprechen", "bereit", "fehler", "durchsage"]


def main() -> None:
    ui = yaml.load((ESPHOME / "projects/orbit/ui.yaml").read_text(), Lader)
    wecker = yaml.load((ESPHOME / "projects/orbit/wecker.yaml").read_text(), Lader)
    luna = yaml.load((ESPHOME / "projects/orbit/luna.yaml").read_text(), Lader)

    lvgl = dict(ui["lvgl"])
    start = dict(lvgl["pages"][0])
    start["widgets"] = start["widgets"] + wecker["lvgl"]["pages"][0]["widgets"]
    lvgl["pages"] = [start] + luna["lvgl"]["pages"]
    lvgl = ohne_aktionen(lvgl)
    lvgl["displays"] = ["bild"]
    lvgl.pop("touchscreens", None)

    szene = [
        {"delay": "2s"},
        {"lvgl.label.update": {"id": "o_uhr_txt", "text": "07:30"}},
        {"lvgl.label.update": {"id": "o_datum_txt", "text": "Mi, 30. Dez"}},
        {"lvgl.label.update": {"id": "o_wecker_txt", "text": "WECKER 06:45"}},
        {"delay": "700ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_start.bmp"}},
    ]
    for nummer, name in enumerate(ZUSTAENDE, start=1):
        szene += [
            {"script.execute": {"id": "luna_zeigen", "zustand": nummer}},
            {"delay": "350ms"},
            {"snapshot.take": {"id": "bild", "filename": f"orbit_luna_{name}.bmp"}},
        ]
    # Boop
    szene += [
        {"script.execute": {"id": "luna_zeigen", "zustand": 3}},
        {"script.execute": "luna_boop"},
        {"delay": "350ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_luna_boop.bmp"}},
        {"delay": "300ms"},
        {"lambda": "exit(0);"},
    ]

    subst = dict(ui["substitutions"])
    subst.update(luna["substitutions"])
    konfig = {
        "substitutions": subst,
        "esphome": {"name": "vorschau-orbit", "on_boot": {"priority": -100, "then": szene}},
        "host": {},
        "logger": {"level": "INFO"},
        "display": [{"platform": "snapshot", "id": "bild", "dimensions": "480x480",
                     "auto_clear_enabled": False, "update_interval": "never"}],
        "font": ui["font"],
        "globals": luna["globals"],
        "select": luna["select"],
        "script": luna["script"],
        "interval": luna["interval"],
        "lvgl": lvgl,
    }
    sys.stdout.write(yaml.dump(konfig, Dumper=Schreiber, allow_unicode=True, sort_keys=False, width=120))


if __name__ == "__main__":
    main()
