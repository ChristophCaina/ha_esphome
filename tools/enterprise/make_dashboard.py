#!/usr/bin/env python3
"""Erzeugt das Enterprise-Dashboard (Lovelace-YAML) für Home Assistant.

    python3 tools/enterprise/make_dashboard.py               # schreibt HomeAssistant/enterprise/dashboard/*.yaml
    python3 tools/enterprise/make_dashboard.py mein_prefix   # anderer Geräte-Prefix

PREFIX = Anfang der Entity-IDs des Geräts (ohne Domain), z. B. bei
button.arbeitszimmer_esp32_s3_box_3_alarm_beenden -> arbeitszimmer_esp32_s3_box_3

THEME gilt nur für dieses Dashboard (pro Ansicht gesetzt) – das übrige HA bleibt,
wie es ist. Den Namen so eintragen, wie er im Profil unter „Design“ erscheint.

Bewusst klassische Kacheln; lc() ist der Haken, falls später doch
HA-LCARS-Klassen (UIX/card-mod) dazukommen sollen.
"""
import re
import sys
from pathlib import Path

PREFIX = sys.argv[1] if len(sys.argv) > 1 else "arbeitszimmer_esp32_s3_box_3"
# ESPHome-Gerätename (esphome: name:) – daraus bildet HA die Aktionen esphome.<node>_<aktion>
NODE = (sys.argv[2] if len(sys.argv) > 2 else "enterprise-lcars").replace("-", "_")

# Effekte sind ESPHome-Aktionen (keine Button-Entities mehr)
ACTIONS = {"Alarmstufe Rot": "alarm_rot", "Alarm beenden": "alarm_beenden",
           "Treffer": "treffer", "Torpedo abfeuern": "torpedo", "Warpsprung": "warpsprung"}


def do(name: str) -> dict:
    if name in ACTIONS:
        return {"action": "perform-action", "perform_action": f"esphome.{NODE}_{ACTIONS[name]}"}
    return {"action": "perform-action", "perform_action": "button.press",
            "target": {"entity_id": e("button", name)}}
THEME = "LCARS Default"


def slug(name: str) -> str:
    """Wie Home Assistant aus dem Entity-Namen die ID bildet (ä->a, ß->ss …)."""
    s = name.lower()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def e(domain: str, name: str) -> str:
    return f"{domain}.{PREFIX}_{slug(name)}"


def lc(card: dict, cls: str) -> dict:
    """Platzhalter für HA-LCARS-Klassen – aktuell bewusst aus (klassische Kacheln)."""
    return card


def press(name: str, icon: str, cls: str = "button-small") -> dict:
    """Taste, die eine ESPHome-Aktion (bzw. einen Button) auslöst."""
    return {"type": "button", "name": name, "icon": icon, "show_state": False,
            "tap_action": do(name)}


def toggle(domain: str, name: str, label: str, icon: str, cls: str = "button-small") -> dict:
    """LCARS-Taste zum Ein/Aus-Schalten (Zustand wird mit angezeigt)."""
    return {"type": "tile", "entity": e(domain, name), "name": label, "icon": icon,
            "tap_action": {"action": "toggle"}, "icon_tap_action": {"action": "toggle"}}


def rows(*items) -> list:
    """(domain, Name, Kurzname) -> Zeilen mit kurzem Namen statt 'ESP32 S3 Box 3 …'."""
    return [{"entity": e(d, n), "name": short} for d, n, short in items]


def section(title: str, *cards) -> dict:
    """LCARS-Block: Kopfbalken, Inhalt mit Seitenbalken, Fußbalken."""
    return {"type": "vertical-stack", "cards": [{"type": "markdown", "content": f"## {title}"}, *cards]}


def grid(cols: int, *cards) -> dict:
    return lc({"type": "grid", "columns": cols, "square": False, "cards": list(cards)}, "middle-left")


def ents(*items, title: str | None = None) -> dict:
    c = {"type": "entities", "entities": rows(*items)}
    if title:
        c["title"] = title
    return lc(c, "middle-left")


bruecke = section(
    "BRÜCKE",
    grid(2,
         press("Alarmstufe Rot", "mdi:alarm-light"),
         press("Alarm beenden", "mdi:alarm-light-off"),
         press("Treffer", "mdi:flash-alert"),
         press("Torpedo abfeuern", "mdi:rocket-launch"),
         press("Warpsprung", "mdi:star-shooting")),
    ents(("media_player", "Sound", "Bordlautsprecher")),
)

beleuchtung = section(
    "BELEUCHTUNG",
    # Fenster mit Helligkeitsregler
    lc({"type": "tile", "entity": e("light", "Fenster Untertasse"), "name": "Fenster Untertasse",
        "features": [{"type": "light-brightness"}]}, "middle-left"),
    lc({"type": "tile", "entity": e("light", "Fenster Stardrive"), "name": "Fenster Stardrive",
        "features": [{"type": "light-brightness"}]}, "middle-left"),
    grid(2,
         toggle("light", "Positionslichter", "Position", "mdi:circle-medium"),
         toggle("light", "Beacons", "Beacons", "mdi:alarm-light-outline"),
         toggle("light", "Deflektor", "Deflektor", "mdi:satellite-uplink"),
         toggle("light", "Impulsantrieb", "Impuls", "mdi:rocket"),
         toggle("light", "Warp links", "Warp L", "mdi:engine"),
         toggle("light", "Warp rechts", "Warp R", "mdi:engine")),
)

energie = section(
    "ENERGIE · SCHÄDEN",
    ents(("select", "Energie Untertasse", "Untertasse"),
         ("select", "Energie Stardrive", "Stardrive"),
         ("select", "Warpgondel links", "Gondel links"),
         ("select", "Warpgondel rechts", "Gondel rechts")),
)

konsole = section(
    "KONSOLE",
    ents(("light", "Display-Beleuchtung", "Display"),
         ("switch", "Präsenz-Automatik", "Präsenz-Automatik"),
         ("switch", "Sprachsteuerung", "Sprachsteuerung"),
         ("switch", "Bildschirm-Töne", "Bildschirm-Töne"),
         ("switch", "Begrüßungston", "Begrüßungston")),
)

einstellungen = section(
    "EINSTELLUNGEN",
    ents(("number", "Dimmen nach", "Dimmen nach"),
         ("number", "Helligkeit gedimmt", "Helligkeit gedimmt"),
         ("number", "Aus nach", "Aus nach"), title="Display"),
)

diagnose = section(
    "SYSTEM",
    ents(("binary_sensor", "Status", "Status"),
         ("sensor", "WLAN-Signal", "WLAN-Signal"),
         ("sensor", "Laufzeit", "Laufzeit"),
         ("sensor", "ESPHome-Version", "ESPHome")),
    grid(1, press("Neustart", "mdi:restart")),
)

dashboard = {
    "title": "Enterprise-D",
    "views": [
        {"title": "Brücke", "path": "bruecke", "icon": "mdi:star-shooting", "theme": THEME,
         "cards": [bruecke, beleuchtung, energie, konsole]},
        {"title": "Technik", "path": "technik", "icon": "mdi:cog", "theme": THEME,
         "cards": [einstellungen, diagnose]},
    ],
}


# ===========================================================================
#  Variante 2: LCARdS-Karten (snootched/lcards) -> enterprise_dashboard_lcards.yaml
#  Nur dokumentierte Optionen: lcards-elbow, lcards-button (preset), lcards-slider
#  (preset pills-basic), lcards-select-menu. Einstellungen bleiben Standard-Karten.
# ===========================================================================
LC_H = 56   # Tastenhöhe in px
THEME_LCARDS = "LCARS Picard [LCARdS Red Accent]"   # Profil aus HA-LCARS, passend zu LCARdS


def l_head(title: str) -> dict:
    return {"type": "custom:lcards-elbow",
            "elbow": {"type": "header-left", "segment": {"bar_width": 90, "bar_height": 20}},
            "text": {"title": {"content": title, "zone": "horizontal_bar", "position": "right"}}}


def l_foot() -> dict:
    return {"type": "custom:lcards-elbow",
            "elbow": {"type": "footer-left", "segment": {"bar_width": 90, "bar_height": 12}}}


def l_label(text: str) -> dict:
    return {"label": {"content": text.upper(), "show": True}}


def l_press(name: str, preset: str = "lozenge") -> dict:
    return {"type": "custom:lcards-button", "preset": preset, "height": LC_H,
            "text": l_label(name), "tap_action": do(name)}


def l_toggle(domain: str, name: str, label: str, preset: str = "lozenge") -> dict:
    return {"type": "custom:lcards-button", "entity": e(domain, name), "preset": preset,
            "height": LC_H, "text": l_label(label),
            "tap_action": {"action": "toggle"}, "hold_action": {"action": "more-info"}}


def l_slider(domain: str, name: str, brightness: bool = True) -> dict:
    c = {"type": "custom:lcards-slider", "entity": e(domain, name), "preset": "pills-basic"}
    if brightness:
        c["control"] = {"attribute": "brightness"}
    return c


def l_select(name: str, cols: int = 3) -> dict:
    return {"type": "custom:lcards-select-menu", "entity": e("select", name),
            "preset": "lozenge", "grid": {"columns": cols}}


def l_grid(cols: int, *cards) -> dict:
    return {"type": "grid", "columns": cols, "square": False, "cards": list(cards)}


def l_block(title: str, *cards) -> dict:
    return {"type": "vertical-stack", "cards": [l_head(title), *cards, l_foot()]}


def l_bar(text: str) -> dict:
    return {"type": "custom:lcards-button", "preset": "bar-label-left", "interactive": False,
            "height": 32, "text": {"label": {"content": text.upper()}}}


lc_bruecke = l_block(
    "BRÜCKE",
    l_grid(2, l_press("Alarmstufe Rot"), l_press("Alarm beenden"),
           l_press("Treffer"), l_press("Torpedo abfeuern"),
           l_press("Warpsprung")),
    l_bar("Bordlautsprecher"),
    l_slider("media_player", "Sound", brightness=False),
)

lc_licht = l_block(
    "BELEUCHTUNG",
    l_grid(2, l_toggle("light", "Fenster Untertasse", "Fenster Untertasse"),
           l_toggle("light", "Fenster Stardrive", "Fenster Stardrive")),
    l_slider("light", "Fenster Untertasse"),
    l_slider("light", "Fenster Stardrive"),
    l_grid(2,
           l_toggle("light", "Positionslichter", "Position"),
           l_toggle("light", "Beacons", "Beacons"),
           l_toggle("light", "Deflektor", "Deflektor"),
           l_toggle("light", "Impulsantrieb", "Impuls"),
           l_toggle("light", "Warp links", "Warp L"),
           l_toggle("light", "Warp rechts", "Warp R")),
)

lc_energie = l_block(
    "ENERGIE",
    l_bar("Untertasse"), l_select("Energie Untertasse"),
    l_bar("Stardrive"), l_select("Energie Stardrive"),
    l_bar("Gondel links"), l_select("Warpgondel links"),
    l_bar("Gondel rechts"), l_select("Warpgondel rechts"),
)

lc_konsole = l_block(
    "KONSOLE",
    l_toggle("light", "Display-Beleuchtung", "Display"),
    l_slider("light", "Display-Beleuchtung"),
    l_grid(2,
           l_toggle("switch", "Präsenz-Automatik", "Präsenz"),
           l_toggle("switch", "Sprachsteuerung", "Sprache"),
           l_toggle("switch", "Bildschirm-Töne", "Töne"),
           l_toggle("switch", "Begrüßungston", "Begrüßung")),
)

dashboard_lcards = {
    "title": "Enterprise-D",
    "views": [
        {"title": "Brücke", "path": "bruecke", "icon": "mdi:star-shooting", "theme": THEME_LCARDS,
         "cards": [lc_bruecke, lc_licht, lc_energie, lc_konsole]},
        {"title": "Technik", "path": "technik", "icon": "mdi:cog", "theme": THEME_LCARDS,
         "cards": [einstellungen, diagnose]},
    ],
}


# ===========================================================================
#  Variante 3: LCARdS-Sektionsstrategien (einfachste) -> enterprise_dashboard_auto.yaml
#  Sections-View + custom:lcars-controls; LCARdS baut die Karten selbst.
# ===========================================================================


def auto(ctype: str, title: str, entities: list, cols: int = 2) -> dict:
    return {"strategy": {"type": ctype, "title": title, "look": "picard", "frame": True,
                         "columns": cols, "target": {"entity_id": entities}}}


def tiles_section(title: str, *items) -> dict:
    cards = [{"type": "heading", "heading": title}]
    for d, n, short in items:
        cards.append({"type": "tile", "entity": e(d, n), "name": short})
    return {"type": "grid", "cards": cards}


dashboard_auto = {
    "title": "Enterprise-D",
    "views": [
        {"title": "Brücke", "path": "bruecke", "icon": "mdi:star-shooting", "type": "sections",
         "theme": THEME_LCARDS, "max_columns": 4,
         "sections": [
             {"type": "grid", "cards": [{"type": "heading", "heading": "BRÜCKE"},
                                        *[press(n, i) for n, i in (
                                            ("Alarmstufe Rot", "mdi:alarm-light"),
                                            ("Alarm beenden", "mdi:alarm-light-off"),
                                            ("Treffer", "mdi:flash-alert"),
                                            ("Torpedo abfeuern", "mdi:rocket-launch"),
                                            ("Warpsprung", "mdi:star-shooting"))]]},
             auto("custom:lcars-controls", "BELEUCHTUNG",
                  [e("light", n) for n in ("Fenster Untertasse", "Fenster Stardrive",
                                           "Positionslichter", "Beacons", "Deflektor",
                                           "Impulsantrieb", "Warp links", "Warp rechts")]),
             tiles_section("ENERGIE",
                           ("select", "Energie Untertasse", "Untertasse"),
                           ("select", "Energie Stardrive", "Stardrive"),
                           ("select", "Warpgondel links", "Gondel links"),
                           ("select", "Warpgondel rechts", "Gondel rechts")),
             auto("custom:lcars-controls", "KONSOLE",
                  [e("light", "Display-Beleuchtung"), e("switch", "Präsenz-Automatik"),
                   e("switch", "Sprachsteuerung"), e("switch", "Bildschirm-Töne"),
                   e("switch", "Begrüßungston")]),
         ]},
        {"title": "Technik", "path": "technik", "icon": "mdi:cog", "theme": THEME_LCARDS,
         "cards": [einstellungen, diagnose]},
    ],
}


def dump(o, ind=0) -> str:
    """Kleiner YAML-Writer (ohne Zusatzpakete)."""
    sp = "  " * ind
    if isinstance(o, dict):
        out = []
        for k, v in o.items():
            if isinstance(v, (dict, list)) and v:
                out.append(f"{sp}{k}:\n{dump(v, ind + 1)}")
            else:
                out.append(f"{sp}{k}: {scalar(v)}")
        return "\n".join(out)
    if isinstance(o, list):
        out = []
        for v in o:
            if isinstance(v, (dict, list)):
                inner = dump(v, ind + 1).lstrip()
                out.append(f"{sp}- {inner}")
            else:
                out.append(f"{sp}- {scalar(v)}")
        return "\n".join(out)
    return sp + scalar(o)


def scalar(v) -> str:
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, (int, float)):
        return str(v)
    if v == [] or v == {}:
        return "[]" if v == [] else "{}"
    return '"' + str(v).replace('"', '\\"') + '"'


for fname, d in (("enterprise_dashboard.yaml", dashboard),
                 ("enterprise_dashboard_lcards.yaml", dashboard_lcards),
                 ("enterprise_dashboard_auto.yaml", dashboard_auto)):
    out = Path(__file__).resolve().parents[2] / "HomeAssistant" / "enterprise" / "dashboard" / fname
    out.write_text(f"# Erzeugt von tools/enterprise/make_dashboard.py – Prefix: {PREFIX}, Theme: {THEME}\n"
                   + dump(d) + "\n", encoding="utf-8")
    print("geschrieben:", out)
