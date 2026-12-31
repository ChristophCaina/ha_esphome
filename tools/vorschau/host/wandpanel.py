#!/usr/bin/env python3
"""Erzeugt die Vorschau-Konfiguration für das LCARS-Wandpanel (Plattform host, Display snapshot).

Nimmt projects/wandpanel/ui.yaml und die Seite LICHT aus projects/wandpanel/konsole_licht.yaml als Grundlage. Auf host gibt es weder Touch noch Hintergrundlicht,
darum fallen Touch, on_idle und das interval weg; Uhr, Datum, Titel und Status setzt die Szene selbst.

Aufruf (aus dem Repo-Stamm):  python3 tools/vorschau/host/wandpanel.py > esphome/vorschau_wandpanel.yaml
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from twotw import ESPHOME, Lader, Schreiber, ohne_aktionen  # noqa: E402


def main() -> None:
    ui = yaml.load((ESPHOME / "projects/wandpanel/ui.yaml").read_text(), Lader)
    licht = yaml.load((ESPHOME / "projects/wandpanel/konsole_licht.yaml").read_text(), Lader)
    musik = yaml.load((ESPHOME / "projects/wandpanel/musik.yaml").read_text(), Lader)
    akku = yaml.load((ESPHOME / "projects/wandpanel/akku.yaml").read_text(), Lader)
    klingel = yaml.load((ESPHOME / "projects/wandpanel/alarm.yaml").read_text(), Lader)
    einst = yaml.load((ESPHOME / "projects/wandpanel/einstellungen.yaml").read_text(), Lader)
    einst_seiten = [{k: v for k, v in p.items() if not k.startswith("on_")}
                    for p in einst["lvgl"]["pages"] if p["id"] == "seite_einst"]
    # Cover kommt auf dem Gerät aus HA (online_image) – in der Vorschau ohne Bild
    for seite in musik["lvgl"]["pages"]:
        seite["widgets"] = [w for w in seite["widgets"] if "image" not in w]
    lvgl = dict(ui["lvgl"])
    lvgl["top_layer"] = {"widgets": ui["lvgl"]["top_layer"]["widgets"] + akku["lvgl"]["top_layer"]["widgets"]}
    lvgl["style_definitions"] = ui["lvgl"]["style_definitions"] + licht["lvgl"]["style_definitions"]
    # on_load/on_unload fragen die Konsole per ESP-NOW an und rufen Skripte/Globals – gibt es auf host nicht
    lvgl["pages"] = [{k: v for k, v in p.items() if k not in ("on_load", "on_unload")} for p in ui["lvgl"]["pages"] + licht["lvgl"]["pages"] + musik["lvgl"]["pages"] + klingel["lvgl"]["pages"]] + einst_seiten
    lvgl = ohne_aktionen(lvgl)
    lvgl["displays"] = ["bild"]
    lvgl.pop("touchscreens", None)
    lvgl.pop("on_idle", None)
    def rahmen(*toene):
        """wie wp_rahmen_faerben: farbige Rahmenflächen und QUITTIEREN in Töne der Alarmfarbe"""
        return ("static const uint32_t T[] = {" + ", ".join(toene) + "};"
                "lv_obj_set_style_bg_color(id(al_quittieren), lv_color_hex(T[1]), LV_PART_MAIN);"
                "lv_obj_t *top = lv_layer_top();"
                "std::vector<uint32_t> farben;"
                "for (uint32_t i = 0; i < lv_obj_get_child_count(top); i++) {"
                "  lv_obj_t *o = lv_obj_get_child(top, i);"
                "  const uint32_t f = lv_color_to_u32(lv_obj_get_style_bg_color(o, LV_PART_MAIN)) & 0xFFFFFF;"
                "  if (f == 0 || lv_obj_get_style_bg_opa(o, LV_PART_MAIN) == LV_OPA_TRANSP) continue;"
                "  size_t k = std::find(farben.begin(), farben.end(), f) - farben.begin();"
                "  if (k == farben.size()) farben.push_back(f);"
                "  lv_obj_set_style_bg_color(o, lv_color_hex(T[k % 4]), LV_PART_MAIN);"
                "}")

    szene = [
        {"delay": "2s"},
        {"lvgl.label.update": {"id": "uhr", "text": "16:42"}},
        {"lvgl.label.update": {"id": "datum", "text": "DO 24.12.2026"}},
        {"lvgl.label.update": {"id": "lcars_status", "text": "BEREIT"}},
        {"lvgl.label.update": {"id": "lcars_akku", "text": "AKKU 87%"}},
        {"delay": "700ms"},
        {"snapshot.take": {"id": "bild", "filename": "wandpanel_start.bmp"}},
        # Seite LICHT mit Beispielstand: Untertasse und Außen an, Stardrive und Gondeln aus
        {"lvgl.page.show": "seite_licht"},
        {"lvgl.label.update": {"id": "lcars_titel", "text": "16:42"}},
        {"lambda": "for (auto *o : {id(lp0), id(lp3)}) lv_obj_add_state(o, LV_STATE_CHECKED);"},
        {"delay": "700ms"},
        {"snapshot.take": {"id": "bild", "filename": "wandpanel_licht.bmp"}},
        # Seite MUSIK mit Beispielstand
        {"lvgl.page.show": "seite_musik"},
        {"lambda": "for (auto *o : {id(mu_vorher), id(mu_pause), id(mu_weiter)}) lv_obj_remove_state(o, LV_STATE_DISABLED);"},
        {"lvgl.label.update": {"id": "mu_titel", "text": "Forever Autumn  –  Justin Hayward"}},
        {"lvgl.label.update": {"id": "mu_rest", "text": "-2:30"}},
        {"lvgl.label.update": {"id": "mu_zustand", "text": "WIEDERGABE"}},
        {"delay": "700ms"},
        {"snapshot.take": {"id": "bild", "filename": "wandpanel_musik.bmp"}},
        # Alarmseite: Violetter Alarm (Klingel Haustür), dann Roter Alarm
        {"lvgl.page.show": "seite_alarm"},
        {"lambda": rahmen("${c_violett}", "${c_violett_hell}", "0x7744AA", "0xB888E0")},
        {"delay": "700ms"},
        {"snapshot.take": {"id": "bild", "filename": "wandpanel_klingel.bmp"}},
        {"lambda": "lv_obj_set_style_bg_color(id(al_titel), lv_color_hex(${c_rot}), LV_PART_MAIN);"
                   "lv_obj_set_style_text_color(id(al_text), lv_color_hex(${c_rot_hell}), LV_PART_MAIN);"
                   "lv_label_set_text(id(al_text), \"ROTER\\nALARM\");"
                   "lv_label_set_text(id(al_ort), \"CONDITION\\nRED\");"
                   "lv_obj_add_flag(id(al_oeffnen), LV_OBJ_FLAG_HIDDEN);"
                   + rahmen("${c_rot}", "${c_rot_hell}", "0x992222", "0xDD6655")},
        {"delay": "700ms"},
        {"snapshot.take": {"id": "bild", "filename": "wandpanel_alarm_rot.bmp"}},
        # Einstellungen und Diagnose mit Beispielwerten (Rahmen wieder in den normalen Farben)
        {"lambda": rahmen("${c_orange}", "${c_peach}", "${c_lila}", "${c_sand}")},
        {"lvgl.page.show": "seite_einst"},
        {"lvgl.label.update": {"id": "e_toene_txt", "text": "TÖNE AN"}},
        {"lvgl.label.update": {"id": "e_aus_txt", "text": "AUS NACH 5 MIN"}},
        {"lvgl.slider.update": {"id": "e_aus", "value": 5}},
        {"lvgl.label.update": {"id": "e_d_version", "text": "2026.12.0-2"}},
        {"lvgl.label.update": {"id": "e_d_esphome", "text": "2027.1.0-DEV JAN 1 2027, 10:30:00"}},
        {"lvgl.label.update": {"id": "e_d_wlan", "text": "-58 DBM"}},
        {"lvgl.label.update": {"id": "e_d_ip", "text": "192.168.52.160"}},
        {"lvgl.label.update": {"id": "e_d_zeit", "text": "0 T  02:14"}},
        {"delay": "700ms"},
        {"snapshot.take": {"id": "bild", "filename": "wandpanel_einstellungen.bmp"}},
        {"delay": "300ms"},
        {"lambda": "exit(0);"},
    ]
    konfig = {
        "substitutions": {**ui["substitutions"], **{k: v for k, v in klingel["substitutions"].items() if k.startswith("c_")}},
        "esphome": {"name": "vorschau-wandpanel", "on_boot": {"priority": -100, "then": szene}},
        "host": {},
        "logger": {"level": "INFO"},
        "display": [{"platform": "snapshot", "id": "bild", "dimensions": "176x640",
                     "auto_clear_enabled": False, "update_interval": "never"}],
        "font": ui["font"] + musik.get("font", []),
        "lvgl": lvgl,
    }
    sys.stdout.write(yaml.dump(konfig, Dumper=Schreiber, allow_unicode=True, sort_keys=False, width=120))


if __name__ == "__main__":
    main()
