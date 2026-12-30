#!/usr/bin/env python3
"""Erzeugt die Vorschau-Konfiguration der Enterprise-Konsole für die Plattform host (#93).

Ablauf:
  1. Arbeitskopie von esphome/ mit Platzhaltern für lokale Dateien (wie die CI-Prüfung)
  2. `esphome config enterprise-control-panel.yaml` → die vollständig aufgelöste Konfiguration
  3. Alles, was es auf host nicht gibt (Board, Audio, Funk, SD, Sprache …), fällt weg; Entitäten, die die
     Oberfläche braucht, werden durch Template-Platzhalter mit derselben id ersetzt; Aktionen und Bedingungen
     an weggefallene Komponenten werden entfernt bzw. „falsch“
  4. Szenen: jede Seite einmal (COMM mit Musik, TIMER mit Timer, alle Einstellungen-Reiter) als BMP

Grafiken und Schriften, die nur lokal liegen (Wappen, Bauplan, TNG-Logo), sind Platzhalter wie in der CI.

Aufruf (Repo-Stamm):  python3 tools/vorschau/host/konsole.py <arbeitsordner>
Ergebnis: <arbeitsordner>/vorschau_konsole.yaml
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

HIER = Path(__file__).resolve().parent
ROOT = HIER.parents[2]
sys.path.insert(0, str(ROOT / "tools/ci"))
import esphome_pruefen as ci  # noqa: E402

GERAET = "enterprise-control-panel.yaml"


# ---- YAML mit ESPHome-Tags lesen/schreiben ----------------------------------------
class Tag:
    def __init__(self, tag, value):
        self.tag, self.value = tag, value


def _tag_lesen(loader, suffix, node):
    if isinstance(node, yaml.ScalarNode):
        return Tag("!" + suffix, loader.construct_scalar(node))
    if isinstance(node, yaml.SequenceNode):
        return Tag("!" + suffix, loader.construct_sequence(node, deep=True))
    return Tag("!" + suffix, loader.construct_mapping(node, deep=True))


class Lader(yaml.SafeLoader):
    pass


Lader.add_multi_constructor("!", _tag_lesen)


class Schreiber(yaml.SafeDumper):
    pass


def _tag_schreiben(d, t):
    if isinstance(t.value, str):
        return d.represent_scalar(t.tag, t.value, style="|" if "\n" in t.value else None)
    if isinstance(t.value, list):
        return d.represent_sequence(t.tag, t.value)
    return d.represent_mapping(t.tag, t.value)


Schreiber.add_representer(Tag, _tag_schreiben)
Schreiber.add_representer(str, lambda d, s: d.represent_scalar("tag:yaml.org,2002:str", s,
                                                               style="|" if "\n" in s else None))


def lam(code: str) -> Tag:
    return Tag("!lambda", code)


# ---- Was bleibt, was ersetzt wird ----------------------------------------------------
BLEIBT = {"esphome", "logger", "globals", "script", "interval", "font", "image", "color", "lvgl", "light",
          "output", "switch", "number", "select", "sensor", "text_sensor", "binary_sensor", "button", "text",
          "datetime", "time", "media_player"}
# Plattformen, die es auf host gibt
GEHT = {"template", "copy", "monochromatic", "binary", "rgb", "rgbw", "rgbww", "cwww", "color_temperature",
        "file", "host"}
# Listen von Entitäten/Plattformen (die übrigen Bereiche wie lvgl, script, globals bleiben unverändert)
ENTITAETEN = {"image", "light", "output", "switch", "number", "select", "sensor", "text_sensor", "binary_sensor",
              "button", "text", "datetime", "time"}
# Aktionen/Bedingungen dieser Bereiche gibt es auf host; alle anderen mit Punkt fallen weg
AKTIONEN_OK = {"logger", "lvgl", "script", "globals", "light", "switch", "number", "select", "sensor", "text_sensor",
               "binary_sensor", "button", "output", "media_player", "component", "display", "snapshot", "time",
               "datetime", "text", "interval"}
LOG_STUFEN = ["NONE", "ERROR", "WARN", "INFO", "DEBUG", "VERBOSE", "VERY_VERBOSE"]

# Ersetzungen im C++ der Lambdas (Hardware-Aufrufe ohne Gegenstück auf host)
LAMBDA_ERSATZ = [
    (r"id\(va\)\.get_timers\(\)", "esphome::vorschau::timers()"),
    (r"id\(sd_audio_source\)->is_loaded\([^)]*\)", "true"),
    (r"heap_caps_get_free_size\([^)]*\)", "(2048u * 1024u)"),
    (r"\besp_random\(\)", "esphome::random_uint32()"),
    (r"\bvoice_assistant::Timer\b", "esphome::vorschau::Timer"),
    # per HA-Aktion gestellte Timer (timer.yaml): globals mit Typ aus voice_assistant gibt es auf host nicht
    (r"id\(lokale_timer\)", "esphome::vorschau::lokale_timer()"),
]


def ids_in(knoten, gefunden=None):
    gefunden = set() if gefunden is None else gefunden
    if isinstance(knoten, dict):
        if isinstance(knoten.get("id"), str):
            gefunden.add(knoten["id"])
        for k, v in knoten.items():
            if k.startswith("on_") or k in ("then", "else", "filters", "condition", "lambda"):
                continue                                  # ids in Automationen sind Verweise, keine Definitionen
            ids_in(v, gefunden)
    elif isinstance(knoten, list):
        for v in knoten:
            ids_in(v, gefunden)
    return gefunden


def platzhalter(domain: str, e: dict) -> dict | None:
    """Template-Ersatz mit derselben id (und Name, damit Bezüge stimmen)."""
    neu = {"id": e["id"]}
    if domain == "media_player":
        return {**neu, "platform": "vorschau_player"}
    if domain in ("sensor", "text_sensor", "binary_sensor", "button"):
        return {**neu, "platform": "template"}
    if domain == "switch":
        return {**neu, "platform": "template", "optimistic": True}
    if domain == "select":
        return {**neu, "platform": "template", "optimistic": True, "options": e.get("options") or LOG_STUFEN,
                "initial_option": (e.get("options") or LOG_STUFEN)[0]}
    if domain == "number":
        return {**neu, "platform": "template", "optimistic": True, "min_value": e.get("min_value", 0),
                "max_value": e.get("max_value", 100), "step": e.get("step", 1)}
    if domain == "output":
        return {**neu, "platform": "template", "type": "float", "write_action": []}
    if domain == "time":
        return {k: v for k, v in e.items() if k.startswith("on_") or k == "id"} | {"platform": "host"}
    return None


def bereinigen(knoten, weg_domains: set, weg_ids: set):
    """Aktionen/Bedingungen an weggefallene Komponenten entfernen, Lambdas umschreiben."""
    if isinstance(knoten, list):
        neu = []
        for v in knoten:
            if isinstance(v, dict) and len(v) == 1:
                schluessel = next(iter(v))
                domain = schluessel.split(".")[0] if "." in schluessel else None
                if domain and domain not in AKTIONEN_OK:
                    continue                      # Aktion an eine Komponente, die es nicht mehr gibt
            neu.append(bereinigen(v, weg_domains, weg_ids))
        return neu
    if isinstance(knoten, dict):
        neu = {}
        for k, v in knoten.items():
            if isinstance(v, dict) and len(v) == 1:   # Bedingung (auch in not/and/or)
                schluessel = next(iter(v))
                if "." in schluessel and schluessel.split(".")[0] not in AKTIONEN_OK:
                    v = {"lambda": lam("return false;")}
            neu[k] = bereinigen(v, weg_domains, weg_ids)
        return neu
    if isinstance(knoten, Tag) and knoten.tag == "!lambda" and isinstance(knoten.value, str):
        code = knoten.value
        for muster, ersatz in LAMBDA_ERSATZ:
            code = re.sub(muster, ersatz, code)
        return Tag("!lambda", code)
    return knoten


ID_REF = re.compile(r"\bid\((\w+)\)")


def fehlende_ids(knoten, bekannt: set) -> set:
    """ids aus Lambdas im Teilbaum, die es nicht (mehr) gibt."""
    if isinstance(knoten, Tag) and isinstance(knoten.value, str):
        return set(ID_REF.findall(knoten.value)) - bekannt
    if isinstance(knoten, dict):
        return set().union(*(fehlende_ids(v, bekannt) for v in knoten.values())) if knoten else set()
    if isinstance(knoten, list):
        return set().union(*(fehlende_ids(v, bekannt) for v in knoten)) if knoten else set()
    return set()


def ohne_fehlende(knoten, bekannt: set):
    """Aktionen mit Lambdas auf fehlende ids entfernen; solche Bedingungen werden „falsch“."""
    if isinstance(knoten, list):
        return [ohne_fehlende(v, bekannt) for v in knoten
                if not (isinstance(v, dict) and len(v) == 1 and fehlende_ids(v, bekannt))]
    if isinstance(knoten, dict):
        neu = {}
        for k, v in knoten.items():
            if isinstance(v, Tag) and fehlende_ids(v, bekannt):
                if k == "lambda":
                    neu[k] = lam("return false;")
                continue                              # z. B. volume: !lambda … → Wert weglassen
            neu[k] = ohne_fehlende(v, bekannt)
        return neu
    return knoten


def aufgeloest(arbeit: Path) -> dict:
    """Arbeitskopie anlegen und die aufgelöste Konfiguration holen (mit Platzhaltern wie die CI)."""
    if arbeit.exists():
        shutil.rmtree(arbeit)
    shutil.copytree(ci.ESPHOME, arbeit, ignore=shutil.ignore_patterns(".esphome", "secrets.yaml", "__pycache__"))
    ci.secrets_schreiben(arbeit)
    for _ in range(100):
        r = subprocess.run(["esphome", "config", GERAET], cwd=arbeit, capture_output=True, text=True)
        if r.returncode == 0:
            break
        m = ci.FEHLT.search(r.stdout + r.stderr)
        if not (m and ci.platzhalter_anlegen(Path(m.group(1)))):
            sys.exit(r.stdout + r.stderr)
    text = r.stdout
    start = re.search(r"^[a-z_]+:", text, re.M)
    (arbeit / "aufgeloest.yaml").write_text(text[start.start():], encoding="utf-8")
    return yaml.load(text[start.start():], Lader)


def main() -> None:
    arbeit = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/vorschau-konsole").resolve()
    konfig = aufgeloest(arbeit)

    weg_domains = {d for d in konfig if d not in BLEIBT}
    neu, weg_ids = {}, set()
    for d in weg_domains:
        weg_ids |= ids_in(konfig[d])
    for domain, inhalt in konfig.items():
        if domain not in BLEIBT:
            continue
        if isinstance(inhalt, list) and domain in ENTITAETEN:
            liste = []
            for e in inhalt:
                if not isinstance(e, dict) or e.get("platform") in GEHT or domain == "image" and e.get("platform") is None:
                    liste.append(e)
                    continue
                if domain == "image":                 # z. B. Cover von Sendspin → Beispielbild
                    liste.append({"platform": "file", "id": e["id"], "type": e.get("type", "RGB565"),
                                  "file": str(HIER / "beispiel_cover.png"),
                                  **({"resize": e["resize"]} if "resize" in e else {})})
                    for unter in ("current_image", "transition_image"):
                        if isinstance(e.get(unter), dict) and "id" in e[unter]:
                            liste.append({"platform": "file", "id": e[unter]["id"], "type": e.get("type", "RGB565"),
                                          "file": str(HIER / "beispiel_cover.png"),
                                          **({"resize": e["resize"]} if "resize" in e else {})})
                    continue
                # Plattformen wie ld2410 oder wifi_info tragen ihre Entitäten verschachtelt (has_target: {id: …})
                for eid in sorted(ids_in(e)):
                    ersatz = platzhalter(domain, {**(e if e.get("id") == eid else {}), "id": eid})
                    if ersatz:
                        liste.append(ersatz)
                        weg_ids.discard(eid)
            neu[domain] = liste
        else:
            neu[domain] = inhalt

    # Standardwerte aus der aufgelösten Konfiguration, die ESPHome beim erneuten Einlesen ablehnt
    for b in neu.get("image", []):
        if b.get("type") != "RGB565":
            b.pop("byte_order", None)

    # Lichter auf Ausgängen, die es nicht gibt (z. B. Display-Licht an LEDC), bekommen Template-Ausgänge
    ausgaenge = {e["id"] for e in neu.get("output", [])}
    for licht in neu.get("light", []):
        out = licht.get("output")
        if isinstance(out, str) and out not in ausgaenge:
            neu.setdefault("output", []).append({"id": out, "platform": "template", "type": "float", "write_action": []})
            ausgaenge.add(out)

    # Media Player: alle als Platzhalter (Sendspin-Gruppe, Lautsprecher-Player …)
    neu["media_player"] = [{"platform": "vorschau_player", "id": e["id"]}
                           for e in konfig.get("media_player", []) if "id" in e]
    weg_domains.discard("media_player")

    # Sprache: va (voice_assistant) gibt es nicht → Timer kommen aus vorschau.h
    neu["globals"] = [g for g in neu.get("globals", []) if "voice_assistant::" not in str(g.get("type", ""))]
    neu = bereinigen(neu, weg_domains, weg_ids)

    neu = ohne_fehlende(neu, ids_in(neu) | {"bild"})

    # Display und LVGL
    lvgl = neu["lvgl"]
    lvgl = lvgl[0] if isinstance(lvgl, list) else lvgl
    lvgl["displays"] = ["bild"]
    lvgl.pop("touchscreens", None)
    neu["lvgl"] = lvgl
    neu["display"] = [{"platform": "snapshot", "id": "bild", "dimensions": "1024x600",
                       "auto_clear_enabled": False, "update_interval": "never"}]

    # esphome: Name, eigene Includes, Szenen statt Start-Automationen
    esp = {k: v for k, v in neu["esphome"].items() if k in ("name", "friendly_name", "includes")}
    esp["name"] = "vorschau-konsole"
    esp["includes"] = [str(HIER / "vorschau.h")]
    reiter = len({i for i in ids_in(lvgl) if re.fullmatch(r"e_t\d+", i)})   # Einstellungen-Reiter
    esp["on_boot"] = {"priority": -100, "then": szenen(reiter)}
    neu["esphome"] = esp
    neu["host"] = {}
    neu["logger"] = {"level": "INFO"}
    neu["external_components"] = [{"source": {"type": "local", "path": str(HIER / "components")},
                                   "components": ["vorschau_player"]}]
    for d in ("time",):
        for e in neu.get(d, []):
            e["platform"] = "host"

    reihenfolge = ["esphome", "host", "logger", "external_components", "display"]
    ausgabe = {k: neu[k] for k in reihenfolge if k in neu} | {k: v for k, v in neu.items() if k not in reihenfolge}
    (arbeit / "vorschau_konsole.yaml").write_text(
        yaml.dump(ausgabe, Dumper=Schreiber, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    print(arbeit / "vorschau_konsole.yaml")


def foto(name: str, warten: str = "800ms") -> list:
    return [{"delay": warten},
            {"snapshot.take": {"id": "bild", "filename": f"konsole_{name}.bmp"}},
            {"delay": "200ms"}]


def seite(name: str, warten: str = "800ms") -> list:
    return [{"lvgl.page.show": {"id": f"page_{name}", "animation": "NONE"}}] + foto(name, warten)


def szenen(reiter: int) -> list:
    """Jede Seite einmal; COMM mit laufender Musik, TIMER mit laufendem Timer, alle Einstellungen-Reiter."""
    schritte = [{"delay": "3s"}]
    for name in ("standby", "conn", "taktik", "licht", "computer", "alarm"):
        schritte += seite(name)
    schritte += [{"lvgl.page.show": {"id": "page_einst", "animation": "NONE"}}]
    for nr in range(reiter):
        schritte += [{"script.execute": {"id": "einst_reiter", "nr": nr}}] + foto(f"einst_{nr}", "500ms")
    # Musik: beide Player spielen, Titel/Interpret/Position wie von Music Assistant
    schritte += [
        {"lambda": lam("""for (auto *mp : {id(enterprise_audio), id(sendspin_group)}) {
  mp->state = media_player::MEDIA_PLAYER_STATE_PLAYING;
  mp->volume = 0.7f;
  mp->publish_state();
}""")},
        {"text_sensor.template.publish": {"id": "ss_title", "state": "Star Trek: The Next Generation Theme"}},
        {"text_sensor.template.publish": {"id": "ss_artist", "state": "Jerry Goldsmith"}},
        {"sensor.template.publish": {"id": "ss_position", "state": 42000}},
        {"sensor.template.publish": {"id": "ss_dauer", "state": 103000}},
    ] + seite("comm", "2500ms")
    # Timer: einer läuft
    schritte += [
        {"lambda": lam("""esphome::vorschau::timers().push_back({"t1", "Nudeln", 600, 299, true});""")},
        {"script.execute": "timer_anzeige"},
    ] + seite("timer", "2500ms")
    return schritte + [{"lambda": lam("exit(0);")}]


if __name__ == "__main__":
    main()
