#!/usr/bin/env python3
"""Erzeugt die Vorschau-Konfiguration für den Orbit (Plattform host, Display snapshot).

Nimmt projects/orbit/ui.yaml (Startseite), den Wecker-Hinweis aus projects/orbit/wecker.yaml und Luna aus
projects/orbit/luna.yaml. Auf host gibt es weder Touch noch Drehrad, darum fallen Touch und Tasten-Aktionen weg;
Uhr, Datum und Wecker setzt die Szene selbst. Danach wird jeder Zustand von Luna einmal gezeigt, zum Schluss die
Einstellungsseite aus projects/orbit/einstellungen.yaml mit Beispielwerten und das Menü aus
projects/orbit/bedienung.yaml, das Schnellfeld aus projects/orbit/schnellfeld.yaml, der Timer und die
Wecker-Seiten aus projects/orbit/wecker_menue.yaml, die Player-Seite aus projects/orbit/player.yaml.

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
    einst = yaml.load((ESPHOME / "projects/orbit/einstellungen.yaml").read_text(), Lader)
    version = yaml.load((ESPHOME / "projects/orbit/version.yaml").read_text(), Lader)
    bedienung = yaml.load((ESPHOME / "projects/orbit/bedienung.yaml").read_text(), Lader)
    schnell = yaml.load((ESPHOME / "projects/orbit/schnellfeld.yaml").read_text(), Lader)
    timer = yaml.load((ESPHOME / "projects/orbit/timer.yaml").read_text(), Lader)
    wecker_menue = yaml.load((ESPHOME / "projects/orbit/wecker_menue.yaml").read_text(), Lader)
    player = yaml.load((ESPHOME / "projects/orbit/player.yaml").read_text(), Lader)
    medien = yaml.load((ESPHOME / "projects/orbit/medien.yaml").read_text(), Lader)

    lvgl = dict(ui["lvgl"])
    start = dict(lvgl["pages"][0])
    start["widgets"] = start["widgets"] + wecker["lvgl"]["pages"][0]["widgets"]
    # Einstellungen: ohne Wisch- und Seiten-Auslöser (auf host gibt es weder Touch noch die Diagnose-Sensoren)
    # Menü: ohne alle Auslöser (auch in der Liste), die Szene wählt selbst aus
    def ohne_ausloeser(wert):
        if isinstance(wert, dict):
            return {k: ohne_ausloeser(v) for k, v in wert.items() if not k.startswith("on_")}
        if isinstance(wert, list):
            return [ohne_ausloeser(v) for v in wert]
        return wert
    einst_seiten = [ohne_ausloeser(seite) for seite in einst["lvgl"]["pages"] if seite["id"] == "o_einst"]
    menue_seiten = [ohne_ausloeser(seite) for seite in bedienung["lvgl"]["pages"] if seite["id"] == "o_menu"]
    schnell_seiten = [ohne_ausloeser(seite) for seite in schnell["lvgl"]["pages"] if seite["id"] == "o_schnell"]
    timer_seiten = [ohne_ausloeser(seite) for seite in timer["lvgl"]["pages"] if seite["id"] == "o_timer"]
    wecker_seiten = [ohne_ausloeser(seite) for seite in wecker_menue["lvgl"]["pages"]]
    player_seiten = [ohne_ausloeser(seite) for seite in player["lvgl"]["pages"]]
    medien_seiten = [ohne_ausloeser(seite) for seite in medien["lvgl"]["pages"]]
    lvgl["pages"] = ([start] + luna["lvgl"]["pages"] + einst_seiten + menue_seiten + schnell_seiten + timer_seiten
                     + wecker_seiten + player_seiten + medien_seiten)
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
        # Einstellungen und Diagnose mit Beispielwerten
        {"lvgl.page.show": "o_einst"},
        {"lvgl.slider.update": {"id": "o_hell", "value": 70}},
        {"lvgl.label.update": {"id": "o_d_esphome", "text": "ESPHome 2027.1.0-dev\n2027-01-01 10:30"}},
        {"lvgl.label.update": {"id": "o_d_wlan", "text": "WLAN -58 dBm"}},
        {"lvgl.label.update": {"id": "o_d_ip", "text": "192.168.52.140"}},
        {"lvgl.label.update": {"id": "o_d_zeit", "text": "Laufzeit 0 T 02:14"}},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_einstellungen.bmp"}},
        {"delay": "300ms"},
        # Menü: erster Eintrag gewählt, dann ein Hinweis zu einem noch fehlenden Eintrag
        {"lvgl.page.show": "o_menu"},
        {"lvgl.roller.update": {"id": "o_menu_rolle", "selected_index": 0, "animated": False}},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_menue.bmp"}},
        {"lvgl.roller.update": {"id": "o_menu_rolle", "selected_index": 3, "animated": False}},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_menue_einstellungen.bmp"}},
        {"delay": "300ms"},
        # Schnellfeld mit Helligkeit 70 %, Mikrofon an
        {"lvgl.page.show": "o_schnell"},
        {"lvgl.arc.update": {"id": "o_schnell_bogen", "value": 70}},
        {"lvgl.label.update": {"id": "o_schnell_wert", "text": "70 %"}},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_schnellfeld.bmp"}},
        {"delay": "300ms"},
        # Timer „Nudeln“ läuft (1 von 2), 3:42 übrig von 5 Minuten
        {"lvgl.page.show": "o_timer"},
        {"lvgl.label.update": {"id": "o_timer_titel", "text": "Nudeln · 1/2"}},
        {"lvgl.arc.update": {"id": "o_timer_bogen", "value": 74}},
        {"lvgl.label.update": {"id": "o_timer_zeit", "text": "03:42"}},
        {"lvgl.label.update": {"id": "o_timer_status", "text": "per Sprache gestellt"}},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_timer.bmp"}},
        {"delay": "300ms"},
        # am Gerät gestellter Timer angehalten, Auswahl „Weiter“
        {"lvgl.label.update": {"id": "o_timer_titel", "text": "Timer"}},
        {"lvgl.widget.hide": "o_timer_status"},
        {"lvgl.widget.show": "o_timer_auswahl"},
        {"lvgl.widget.update": {"id": "o_timer_weiter", "border_color": 0xE8B974}},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_timer_angehalten.bmp"}},
        {"delay": "300ms"},
        {"lvgl.widget.show": "o_timer_status"},
        {"lvgl.widget.hide": "o_timer_auswahl"},
        # Wecker: Liste (Wecker 1 an, gewählt), Bearbeiten (Minute gewählt), Klingeln
        {"lvgl.page.show": "o_wecker"},
        {"lvgl.widget.update": {"id": "o_wl_1", "border_color": 0xE8B974}},
        {"lvgl.widget.update": {"id": "o_wl_1_an", "state": {"checked": True}}},
        {"lvgl.label.update": {"id": "o_wl_1_zeit", "text": "06:45"}},
        {"lvgl.label.update": {"id": "o_wl_2_zeit", "text": "09:00", "text_color": 0x6E665C}},
        {"lvgl.label.update": {"id": "o_wl_2_tage", "text": "Wochenende"}},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_wecker.bmp"}},
        {"delay": "300ms"},
        {"lvgl.page.show": "o_wecker_edit"},
        {"lvgl.widget.update": {"id": "o_we_an", "state": {"checked": True}}},
        {"lvgl.label.update": {"id": "o_we_h", "text": "06", "text_color": 0xF2EDE4}},
        {"lvgl.label.update": {"id": "o_we_m", "text": "45", "text_color": 0xE8B974}},
    ] + [
        {"lvgl.widget.update": {"id": f"o_we_tag_{bit}", "bg_color": 0xE8B974}} for bit in range(1, 6)
    ] + [
        {"lvgl.label.update": {"id": f"o_we_tag_{bit}_txt", "text_color": 0x0E0D0C}} for bit in range(1, 6)
    ] + [
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_wecker_bearbeiten.bmp"}},
        {"delay": "300ms"},
        {"lvgl.page.show": "o_alarm"},
        {"lvgl.label.update": {"id": "o_alarm_uhr", "text": "06:45"}},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_wecker_klingelt.bmp"}},
        {"delay": "300ms"},
        # Player: Musik läuft (Pause-Knopf), 40 % des Titels
        {"lvgl.page.show": "o_player_seite"},
        {"lvgl.label.update": {"id": "o_pl_uhr_txt", "text": "07:30"}},
        {"lvgl.label.update": {"id": "o_pl_titel_txt", "text": "Forever Autumn"}},
        {"lvgl.label.update": {"id": "o_pl_kuenstler_txt", "text": "Jeff Wayne"}},
        {"lvgl.label.update": {"id": "o_pl_toggle_txt", "text": "\U000F03E4"}},
        {"lvgl.arc.update": {"id": "o_pl_bogen", "value": 40}},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_player.bmp"}},
        {"delay": "300ms"},
        # Medien-Auswahl und eine Liste (Radio-Favoriten) mit Beispielwerten
        {"lvgl.page.show": "o_medien"},
        {"lvgl.roller.update": {"id": "o_medien_rolle", "selected_index": 1, "animated": False}},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_medien.bmp"}},
        {"delay": "300ms"},
        {"lvgl.page.show": "o_medien_liste"},
        {"lvgl.label.update": {"id": "o_ml_titel", "text": "Radio"}},
        {"lvgl.widget.hide": "o_ml_hinweis"},
        {"lvgl.widget.show": "o_ml_rolle"},
        {"lambda": 'lv_roller_set_options(id(o_ml_rolle)->obj, "SWR3\\nDLF Kultur\\nbigFM\\nRadio Bob!\\nWeitere ...", '
                   'LV_ROLLER_MODE_NORMAL); lv_roller_set_selected(id(o_ml_rolle)->obj, 1, LV_ANIM_OFF);'},
        {"delay": "500ms"},
        {"snapshot.take": {"id": "bild", "filename": "orbit_medien_liste.bmp"}},
        {"delay": "300ms"},
        {"lambda": "exit(0);"},
    ]

    subst = dict(ui["substitutions"])
    subst.update(luna["substitutions"])
    subst.update(version["substitutions"])
    subst.update({"min_version": "2026.12.0", "build_kennung": ""})
    konfig = {
        "substitutions": subst,
        "esphome": {"name": "vorschau-orbit", "on_boot": {"priority": -100, "then": szene}},
        "host": {},
        "logger": {"level": "INFO"},
        "display": [{"platform": "snapshot", "id": "bild", "dimensions": "480x480",
                     "auto_clear_enabled": False, "update_interval": "never"}],
        "font": ui["font"] + einst["font"] + bedienung["font"] + schnell["font"] + player["font"],
        "image": bedienung["image"],
        "globals": luna["globals"],
        "select": luna["select"],
        "script": luna["script"],
        "interval": luna["interval"],
        "lvgl": lvgl,
    }
    sys.stdout.write(yaml.dump(konfig, Dumper=Schreiber, allow_unicode=True, sort_keys=False, width=120))


if __name__ == "__main__":
    main()
