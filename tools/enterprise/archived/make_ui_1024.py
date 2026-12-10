#!/usr/bin/env python3
"""Erzeugt enterprise/ui_1024x600.yaml (+ ui/lcars_dbl1024_[l|r].yaml) aus der 480×320-Oberfläche.

  python3 tools/enterprise/make_ui_1024.py

Gleiche Seiten, IDs und Logik wie ui_480x320.yaml – nur für 7" 1024×600 (ESP32-P4).
Umrechnung passend zu make_lcars_bg.py (Raster 320×240, links/rechts verankert):
  Maßstab 480 -> 1024: K = 1,5 (gemeinsam mit make_lcars_bg.K_1024 = 2,0 im 320er-Raster)
  y:  Inhalt × K (oben verankert), Statuszeile/unterer Winkel unten verankert (dazwischen schwarz)
  x:  Seitenleiste (0–64) × K, Inhaltsbereich (64–480 → 96–1024) linear gestreckt
      (Tasten/Leisten werden etwas breiter, Steuerkreuz bleibt rund)
  Absolute Widgets (Seiten-/top_layer-Ebene) bekommen x/width über diese Abbildung,
  verschachtelte Widgets, Stile und Vorlagen werden gleichmäßig × K skaliert.
Alarm-Rot: statt fünf zusätzlicher roter Vollbild-Hintergründe (je 1,2 MB Flash) liegt über
jedem Hintergrund ein Rot-Filter (blend_mode MULTIPLY: Schwarz bleibt schwarz, Farben werden rot).
Flash sparen: Vollbilder (Hintergründe, Standby) werden in Kacheln zerlegt – nur Bereiche mit Inhalt
landen im Flash (img/tiles1024/), schwarze Flächen nicht. Ein Hintergrund schrumpft so von 1,2 MB auf
rund 0,3–0,6 MB; sonst passt die Firmware nicht in 16-MB-Boards (CrowPanel).
Nicht von Hand bearbeiten – Änderungen in ui_480x320.yaml machen und neu erzeugen.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap, CommentedSeq

ROOT = Path(__file__).resolve().parents[2] / "esphome" / "enterprise"
SRC, DST = ROOT / "ui_480x320.yaml", ROOT / "ui_1024x600.yaml"
TPL = {"ui/lcars_dbl480_l.yaml": "ui/lcars_dbl1024_l.yaml",
       "ui/lcars_dbl480_r.yaml": "ui/lcars_dbl1024_r.yaml"}
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_lcars_bg as bg                              # gemeinsamer Maßstab mit den Hintergründen
K = bg.K_1024 / (320 / 240)                             # 480er -> 1024er: 1,5 (vorher 1,875 – zu groß auf 9")
W_SRC, W_DST = 480, 1024
SIDE_SRC = 64                                           # Seitenleiste (480er-Raster) …
SIDE_DST = SIDE_SRC * K                                 # … bleibt gleichmäßig skaliert
Y_SPLIT = bg.YB * 320 / 240                             # 480er-y: darüber oben, darunter unten verankert

GEO = {"x", "y", "width", "height", "radius", "pad_all", "pad_row", "pad_column",
       "pad_left", "pad_right", "pad_top", "pad_bottom", "size"}


RED_SCRIPT = """
- id: ui_bg_red
  parameters:
    red: bool
  then:
    - lambda: |-
        for (lv_obj_t *o : {{{ovs}}}) {{
          if (red) lv_obj_remove_flag(o, LV_OBJ_FLAG_HIDDEN);
          else lv_obj_add_flag(o, LV_OBJ_FLAG_HIDDEN);
        }}
"""
RED_OVERLAY = ("- obj: {{id: red_ov_p{n}, x: 0, y: 0, width: 1024, height: 600, bg_color: 0xFF4433, bg_opa: COVER, "
               "blend_mode: MULTIPLY, border_width: 0, radius: 0, pad_all: 0, clickable: false, "
               "scrollable: false, hidden: true}}")


def X(x):
    """480er-x → 1024er-x: Seitenleiste gleichmäßig, Inhaltsbereich linear in die Breite."""
    if x <= SIDE_SRC:
        return x * K
    return SIDE_DST + (x - SIDE_SRC) * (W_DST - SIDE_DST) / (W_SRC - SIDE_SRC)


def Y(y):
    """480er-y → 1024er-y: Inhalt gleichmäßig (oben verankert), Statuszeile unten verankert."""
    if y <= Y_SPLIT:
        return y * K
    return 600 - (320 - y) * K


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def uni(m):
    """Geometrie einer Map gleichmäßig skalieren (rekursiv für Unter-Maps wie indicator/knob)."""
    for k, v in list(m.items()):
        if k in GEO and num(v):
            m[k] = round(v * K)
        elif k == "widgets" and isinstance(v, list):
            for w in v:
                widget(w, absolute=False)
        elif isinstance(v, dict):
            uni(v)


def widget(item, absolute):
    if not isinstance(item, dict) or len(item) != 1:
        return
    (kind, props), = item.items()
    if not isinstance(props, dict):
        return
    inc = props.get("widgets")
    if hasattr(inc, "tag") and isinstance(inc, dict) and inc.get("file") in TPL:
        inc["file"] = TPL[inc["file"]]          # Vorlage: wird separat skaliert
        v = inc.get("vars", {})
        if str(v.get("ir", "")).isdigit():       # Radius Symbolfeld mitskalieren
            v["ir"] = str(round(int(v["ir"]) * K))
    # Steuerkreuz (conn_hot + Torpedo-LED) ist im Hintergrund gleichmäßig skaliert -> nicht strecken
    anchored = (absolute and "align" not in props and num(props.get("x"))
                and props.get("styles") != "conn_hot" and props.get("id") != "torpedo_led")
    x0 = props.get("x")
    y0 = props.get("y")
    for k, v in list(props.items()):
        if k == "x" and anchored:
            props[k] = round(X(v))
        elif k == "width" and anchored and num(v):
            props[k] = round(X(x0 + v) - X(x0))
        elif k == "y" and anchored and num(v):
            props[k] = round(Y(v))
        elif k == "height" and anchored and num(v) and num(y0):
            # nur hohe Elemente (Seitenleisten, senkrechte Regler) über die Fuge strecken,
            # kleine (Regler, Tasten, Statuszeile) behalten ihre Höhe
            props[k] = round(Y(y0 + v) - Y(y0)) if v >= 80 else round(v * K)
        elif k in GEO and num(v):
            props[k] = round(v * K)
        elif k == "widgets" and isinstance(v, list):
            for w in v:
                widget(w, absolute=False)
        elif isinstance(v, dict) and k != "widgets":
            uni(v)


def convert_ui(yaml):
    doc = yaml.load(SRC.read_text())
    for f in doc.get("font", []):
        f["size"] = round(f["size"] * K)
        f["id"] = f["id"]
    imgs = [im for im in doc.get("image", []) if not im["id"].endswith("_red")]
    for im in imgs:
        im["file"] = im["file"].replace("480x320_bg_", "1024x600_bg_").replace("480x320_LCARS_", "1024x600_LCARS_")
    doc["image"] = CommentedSeq(imgs)
    # Alarm-Rot über Filter-Ebenen statt roter Bilder
    n_pages = len(doc["lvgl"]["pages"])
    ovs = ", ".join(f"id(red_ov_p{n})" for n in range(1, n_pages + 1))
    red_script = yaml.load(RED_SCRIPT.format(ovs=ovs))
    doc["script"] = red_script
    # Hauptschirm-Bild: Größe wie das (gestreckte) Bildfeld x 72 / 224 x 168
    sub = doc["substitutions"]
    sub["hs_img_w"] = str(round(X(72 + 224) - X(72)))
    sub["hs_img_h"] = str(round(int(sub["hs_img_h"]) * K))
    doc["touchscreen"][0]["id"].value = "p4_touch"     # !extend <touch>
    lv = doc["lvgl"]
    lv["displays"] = CommentedSeq(["p4_lcd"]); lv["displays"].fa.set_flow_style()
    lv["touchscreens"] = CommentedSeq(["p4_touch"]); lv["touchscreens"].fa.set_flow_style()
    for st in lv["style_definitions"]:
        uni(st)
    for w in lv["top_layer"]["widgets"]:
        widget(w, absolute=True)
    for n, page in enumerate(lv["pages"], 1):
        ws = page.get("widgets", [])
        for w in ws:
            widget(w, absolute=True)
        # Rot-Filter direkt über dem Hintergrundbild (unter allen Bedienelementen)
        ov = yaml.load(RED_OVERLAY.format(n=n))
        ws.insert(1, ov[0])
    # Vollbilder kacheln (Flash sparen)
    tiles = tile_images(doc)
    tile_widgets(lv["top_layer"]["widgets"], tiles)
    for page in lv["pages"]:
        tile_widgets(page.get("widgets", []), tiles)
    return doc


TILE = 16                                               # Kachelraster in Pixeln
BLACK_MAX = 15                                          # Kanalwert bis hier gilt als Schwarz (Rauschen in Fotos/Renderings)
TILE_DIR = "img/tiles1024"


def tile_rects(mask, c=TILE):
    """Nicht-schwarze Bereiche als wenige Rechtecke (Raster c): Läufe je Zeile, gleiche Läufe vertikal vereinigt."""
    H, W = mask.shape
    gh, gw = (H + c - 1) // c, (W + c - 1) // c
    g = np.zeros((gh, gw), bool)
    for y in range(gh):
        for x in range(gw):
            g[y, x] = mask[y * c:(y + 1) * c, x * c:(x + 1) * c].any()
    out, open_ = [], {}
    for y in range(gh + 1):
        cur = []
        if y < gh:
            x = 0
            while x < gw:
                if g[y, x]:
                    x0 = x
                    while x < gw and g[y, x]:
                        x += 1
                    cur.append((x0, x))
                else:
                    x += 1
        new = {}
        for r in cur:
            new[r] = open_.pop(r) if r in open_ else y
        for r, y0 in open_.items():
            out.append((r[0] * c, y0 * c, min(r[1] * c, W), min(y * c, H)))
        open_ = new
    return sorted(out, key=lambda r: (r[1], r[0]))


def tile_images(doc):
    """Ersetzt Vollbild-Bilder (1024 × 600) durch Kacheln; liefert {bild_id: [(kachel_id, x, y)]}."""
    tiles, keep = {}, CommentedSeq()
    (ROOT / TILE_DIR).mkdir(exist_ok=True)
    for old in (ROOT / TILE_DIR).glob("*.png"):
        old.unlink()
    for im in doc["image"]:
        path = ROOT.parent / im["file"]
        if not path.exists():
            keep.append(im)                  # z. B. Standby-Bild noch nicht im Repo -> unverändert
            continue
        img = Image.open(path).convert("RGB")
        if img.size != (1024, 600):
            keep.append(im)
            continue
        a = np.asarray(img)
        rects = tile_rects(a.max(2) > BLACK_MAX)
        tiles[im["id"]] = []
        for i, (x0, y0, x1, y1) in enumerate(rects):
            tid = f"{im['id']}_t{i}"
            fn = f"{TILE_DIR}/{im['id']}_{i}.png"
            img.crop((x0, y0, x1, y1)).save(ROOT / fn, optimize=True)
            t = CommentedMap(platform="file", file=f"enterprise/{fn}", id=tid, type=im.get("type", "RGB565"))
            t.fa.set_flow_style()
            keep.append(t)
            tiles[im["id"]].append((tid, x0, y0))
    doc["image"] = keep
    return tiles


def tile_widgets(ws, tiles):
    """Bild-Widgets mit gekacheltem Bild -> schwarzer Container (gleiche ID/Flags) mit Kachel-Bildern."""
    for n, w in enumerate(ws):
        if "image" not in w or w["image"].get("src") not in tiles:
            continue
        im = w["image"]
        box = CommentedMap()
        if "id" in im:
            box["id"] = im["id"]
        box.update(x=0, y=0, width=1024, height=600, radius=0, border_width=0, pad_all=0,
                   bg_color=0x000000, bg_opa="COVER", scrollable=False)
        box["clickable"] = im.get("clickable", False)
        if "hidden" in im:
            box["hidden"] = im["hidden"]
        kids = CommentedSeq()
        for tid, x, y in tiles[im["src"]]:
            k = CommentedMap(src=tid, x=x, y=y)
            k.fa.set_flow_style()
            kids.append(CommentedMap(image=k))
        box["widgets"] = kids
        ws[n] = CommentedMap(obj=box)


def convert_tpl(yaml, src, dst):
    items = yaml.load((ROOT / src).read_text())
    for w in items:
        widget(w, absolute=False)
    return items


def main():
    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.width = 4096
    head = ("# ============================================================================\n"
            "#  Enterprise – LCARS-Oberfläche 1024 x 600 (7\" ESP32-P4, Waveshare P4-WIFI6-Touch-LCD-7B)\n"
            "#  ERZEUGT aus ui_480x320.yaml mit tools/enterprise/make_ui_1024.py – nicht von Hand ändern.\n"
            "#  Gleiche Seiten, IDs und Logik; erwartet display p4_lcd, touchscreen p4_touch\n"
            "#  (boards/waveshare_p4_7b.yaml). Hintergründe: img/1024x600_bg_*.png (make_lcars_bg.py)\n"
            "# ============================================================================\n")
    doc = convert_ui(yaml)
    import io
    buf = io.StringIO()
    yaml.dump(doc, buf)
    body = buf.getvalue()
    body = body[body.index("substitutions:"):]      # alten 480er-Kopf weglassen
    DST.write_text(head + body)
    for s, d in TPL.items():
        items = convert_tpl(yaml, s, d)
        with (ROOT / d).open("w") as fh:
            fh.write(f"# ERZEUGT aus {Path(s).name} mit tools/enterprise/make_ui_1024.py (× {K:g}) – nicht von Hand ändern.\n")
            yaml.dump(items, fh)
    print("geschrieben:", DST.name, *TPL.values())


if __name__ == "__main__":
    main()
