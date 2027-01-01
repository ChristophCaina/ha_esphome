#!/usr/bin/env python3
"""Erzeugt die Vorschau-Konfiguration für den TWOTW-Player (Plattform host, Display snapshot) – #93.

Nimmt projects/twotw/ui.yaml unverändert als Grundlage und ersetzt nur, was es auf host nicht gibt:
Display/Touch, Sendspin-Cover (Beispielbild), Media Player, Sensoren, Sprache, Zeit. Tasten-Aktionen
fallen weg. Beim Start werden die Szenen nacheinander gezeigt und als BMP gespeichert.

Aufruf (aus dem Repo-Stamm):  python3 tools/vorschau/host/twotw.py [amoled|box3] > esphome/vorschau_twotw.yaml
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
ESPHOME = ROOT / "esphome"


class Tag:
    def __init__(self, tag: str, value):
        self.tag, self.value = tag, value


def _konstruiere(loader, suffix, node):
    if isinstance(node, yaml.ScalarNode):
        wert = loader.construct_scalar(node)
    elif isinstance(node, yaml.SequenceNode):
        wert = loader.construct_sequence(node, deep=True)
    else:
        wert = loader.construct_mapping(node, deep=True)
    return Tag("!" + suffix, wert)


def _darstellen(dumper, daten: Tag):
    if isinstance(daten.value, str):
        stil = "|" if "\n" in daten.value else None
        return dumper.represent_scalar(daten.tag, daten.value, style=stil)
    if isinstance(daten.value, list):
        return dumper.represent_sequence(daten.tag, daten.value)
    return dumper.represent_mapping(daten.tag, daten.value)


class Lader(yaml.SafeLoader):
    pass


class Schreiber(yaml.SafeDumper):
    pass


Lader.add_multi_constructor("!", _konstruiere)
Schreiber.add_representer(Tag, _darstellen)


def _str_mehrzeilig(dumper, text: str):
    return dumper.represent_scalar("tag:yaml.org,2002:str", text, style="|" if "\n" in text else None)


Schreiber.add_representer(str, _str_mehrzeilig)

ENTFERNEN = {"on_click", "on_value", "on_press", "on_release", "on_long_press"}


def ohne_aktionen(knoten):
    """Tasten- und Regler-Aktionen entfernen (sie rufen Komponenten auf, die es auf host nicht gibt)."""
    if isinstance(knoten, dict):
        return {k: ohne_aktionen(v) for k, v in knoten.items() if k not in ENTFERNEN}
    if isinstance(knoten, list):
        return [ohne_aktionen(v) for v in knoten]
    return knoten


def main() -> None:
    variante = sys.argv[1] if len(sys.argv) > 1 else "amoled"
    ui = yaml.load((ESPHOME / "projects/twotw/ui.yaml").read_text(), Lader)

    subst = dict(ui["substitutions"])
    if variante == "box3":
        geraet = yaml.load((ESPHOME / "twotw-player-box3.yaml").read_text(), Lader)
        subst.update({k: v for k, v in geraet.get("substitutions", {}).items() if k.startswith("ui_")})
        breite, hoehe = 320, 240
    else:
        breite = hoehe = 466
    subst["ui_display"] = "bild"

    # Bilder: Hintergrund wie im Gerät, Cover aus einem Beispielbild
    bilder = [b for b in ui["image"] if b.get("platform") != "sendspin"]
    cover = "../tools/vorschau/host/beispiel_cover.png"
    for bid in ("cover_bild", "cover_vorher"):
        bilder.append({"platform": "file", "file": cover, "id": bid, "type": "RGB565",
                       "resize": "${ui_cover}x${ui_cover}"})

    # Einstellungen: Seite ohne Wisch- und Seiten-Auslöser (auf host gibt es weder Touch noch Diagnose-Sensoren)
    einst = yaml.load((ESPHOME / "projects/twotw/einstellungen.yaml").read_text(), Lader)
    version = yaml.load((ESPHOME / "projects/twotw/version.yaml").read_text(), Lader)
    subst.update(version["substitutions"])
    subst.update({"min_version": "2026.12.0", "build_kennung": ""})
    lvgl = dict(ui["lvgl"])
    lvgl["pages"] = list(lvgl["pages"]) + [
        {k: v for k, v in seite.items() if not k.startswith("on_")}
        for seite in einst["lvgl"]["pages"] if seite["id"] == "seite_einst"
    ]
    lvgl = ohne_aktionen(lvgl)
    lvgl["displays"] = ["bild"]
    lvgl.pop("touchscreens", None)
    for anim in lvgl.get("animations", []):
        anim.pop("on_stop", None)

    def szene(name: str, schritte: list) -> list:
        return schritte + [
            {"script.execute": "uhr_stellen"},
            {"script.execute": "ui_aktualisieren"},
            {"delay": "700ms"},
            {"snapshot.take": {"id": "bild", "filename": f"twotw_{variante}_{name}.bmp"}},
            {"delay": "300ms"},
        ]

    spielt = Tag("!lambda", "id(twotw_audio)->state = media_player::MEDIA_PLAYER_STATE_PLAYING;\n"
                            "id(twotw_audio)->volume = 0.6f;")
    def hintergrund(bild: str) -> dict:
        return {"lvgl.image.update": {"id": "hintergrund", "src": bild}}

    ablauf = (
        szene("uhr", [])
        # Wechselbilder des Hintergrunds, danach wieder Mars
        + szene("hg_sternwarte", [hintergrund("img_hg_sternwarte")])
        + szene("hg_zylinder", [hintergrund("img_hg_zylinder")])
        + szene("hg_fenster", [hintergrund("img_hg_fenster")])
        + szene("hg_flucht", [hintergrund("img_hg_flucht")])
        + szene("hg_herbst", [hintergrund("img_hg_herbst")])
        + szene("hg_schiff", [hintergrund("img_hg_schiff")])
        + szene("hg_kirche", [hintergrund("img_hg_kirche")])
        + szene("hg_strasse", [hintergrund("img_hg_strasse")])
        + szene("hg_bruecke", [hintergrund("img_hg_bruecke")])
        + szene("hg_artillerist", [hintergrund("img_hg_artillerist")])
        + szene("hg_london", [hintergrund("img_hg_london")])
        + [hintergrund("img_hintergrund")]
        + szene("player", [
            {"lambda": spielt.value},
            {"text_sensor.template.publish": {"id": "ss_title", "state": "The Eve of the War"}},
            {"text_sensor.template.publish": {"id": "ss_artist", "state": "Jeff Wayne"}},
            {"sensor.template.publish": {"id": "ss_position", "state": 102000}},
            {"sensor.template.publish": {"id": "ss_dauer", "state": 245000}},
            {"lvgl.image.update": {"id": "cover", "src": "cover_bild"}},
            {"lvgl.image.update": {"id": "cover_alt", "src": "cover_bild"}},   # oberes Bild der Überblendung
            {"lvgl.widget.show": "cover_rund"},
        ])
        + szene("zuhoeren", [{"globals.set": {"id": "va_phase", "value": "1"}}])
        # Einstellungen und Diagnose mit Beispielwerten
        + [
            {"lvgl.page.show": "seite_einst"},
            {"lvgl.slider.update": {"id": "e_ruhe", "value": 5}},
            {"lvgl.label.update": {"id": "e_ruhe_txt", "text": "Ruhe nach 5 min"}},
            {"lvgl.label.update": {"id": "e_d_esphome", "text": "ESPHome 2027.1.0-dev\nJan 1 2027, 10:30:00"}},
            {"lvgl.label.update": {"id": "e_d_wlan", "text": "WLAN -58 dBm"}},
            {"lvgl.label.update": {"id": "e_d_ip", "text": "192.168.52.150"}},
            {"lvgl.label.update": {"id": "e_d_zeit", "text": "Laufzeit 0 T 02:14"}},
            {"delay": "700ms"},
            {"snapshot.take": {"id": "bild", "filename": f"twotw_{variante}_einstellungen.bmp"}},
            {"delay": "300ms"},
            {"lambda": "exit(0);"},
        ]
    )

    konfig = {
        "substitutions": subst,
        "esphome": {"name": f"vorschau-twotw-{variante}",
                    "on_boot": {"priority": -100, "then": [{"delay": "2s"}] + ablauf}},
        "host": {},
        "logger": {"level": "INFO"},
        "external_components": [{"source": {"type": "local", "path": "../tools/vorschau/host/components"},
                                  "components": ["vorschau_player"]}],
        "display": [{"platform": "snapshot", "id": "bild", "dimensions": f"{breite}x{hoehe}",
                     "auto_clear_enabled": False, "update_interval": "never"}],
        "font": ui["font"],
        "image": bilder,
        "lvgl": lvgl,
        # hg_berechnen braucht das Sendspin-Cover, das es in der Vorschau nicht gibt
        "script": [sk for sk in ui["script"] if sk.get("id") != "hg_berechnen"],
        "time": [{"platform": "host", "id": "ha_time", "timezone": "Europe/Berlin"}],
        "media_player": [{"platform": "vorschau_player", "id": "twotw_audio"},
                         {"platform": "vorschau_player", "id": "sendspin_group"}],
        "text_sensor": [{"platform": "template", "id": "ss_title"},
                        {"platform": "template", "id": "ss_artist"}],
        "sensor": [{"platform": "template", "id": "ss_position"},
                   {"platform": "template", "id": "ss_dauer"}],
        "switch": [{"platform": "template", "id": "mikro_stumm", "optimistic": True},
                   ],
        # Auswahl „Hintergrund bei Musik“ (ui.yaml); ohne Cover gibt es kein gerechnetes Bild
        "select": [{"platform": "template", "id": "hintergrund_musik", "optimistic": True,
                    "options": ["Schwarz", "Coverfarbe", "Cover weich"], "initial_option": "Schwarz"}],
        "globals": [{"id": "va_phase", "type": "int", "initial_value": "0"},
                    {"id": "ansicht_neu", "type": "bool", "initial_value": "false"},
                    {"id": "hg_bereit", "type": "bool", "initial_value": "false"}],
    }
    text = yaml.dump(konfig, Dumper=Schreiber, allow_unicode=True, sort_keys=False, width=120)
    # Lambdas in Skripten bleiben Tag-Objekte; die Szene oben nutzt einfache Strings → als Lambda markieren
    text = re.sub(r"(- lambda: )(\|)", r"\1!lambda \2", text)
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
