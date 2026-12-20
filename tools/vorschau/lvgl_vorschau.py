#!/usr/bin/env python3
"""Vorschau einer LVGL-Seite als PNG – ohne Gerät, direkt aus der ESPHome-YAML.

Lädt die Geräte-Datei wie ESPHome (Pakete, Substitutionen, !extend) und zeichnet die Widgets
einer Seite nach: obj/button (Fläche, Rundung, Rand), label, bar/slider, image, line.
Es ist eine Näherung – Schrift-Feinheiten, Themes und Animationen fehlen –, reicht aber, um
Position, Größe und Farben zu prüfen.

Aufruf (aus dem Repo-Wurzelverzeichnis):
  python tools/vorschau/lvgl_vorschau.py esphome/enterprise_control_panel.yaml page_comm vorschau.png \
      --secrets tools/ci/secrets_dummy.yaml --zeige med_cover_rahmen \
      --text med_title="Zefix – Bayerische Nacht" --text med_state=WIEDERGABE \
      --schrift Antonio=/pfad/Antonio.ttf --schrift mdi=/pfad/materialdesignicons-webfont.ttf

Braucht: esphome (gleiche Version wie im Repo), Pillow.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import shutil
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

SKAL = 2  # intern doppelt zeichnen, dann verkleinern = glatte Kanten

LV_PAD_STD = 0  # Standard-Abstand, wenn nichts gesetzt ist (Seiten/Objekte hier meist pad_all: 0)


# ---------------------------------------------------------------- Konfiguration laden
def lade_konfig(geraet: Path, secrets: Path | None) -> dict:
    from esphome import yaml_util
    from esphome.components.packages import do_packages_pass, merge_packages
    from esphome.components.substitutions import do_substitution_pass
    from esphome.config import resolve_extend_remove
    from esphome.core import CORE

    arbeit = Path(tempfile.mkdtemp(prefix="vorschau_"))
    shutil.copytree(geraet.parent, arbeit, dirs_exist_ok=True)
    if secrets:
        shutil.copy(secrets, arbeit / "secrets.yaml")
    datei = arbeit / geraet.name
    CORE.config_path = datei
    konfig = yaml_util.load_yaml(datei)
    konfig = do_packages_pass(konfig)
    konfig = do_substitution_pass(konfig, None)
    konfig = merge_packages(konfig)
    resolve_extend_remove(konfig)
    return konfig


def als_liste(wert):
    if wert is None:
        return []
    return wert if isinstance(wert, list) else [wert]


# ---------------------------------------------------------------- Werte umrechnen
FARBNAMEN = {"black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0)}


def farbe(wert, standard=(255, 255, 255)):
    if wert is None:
        return standard
    if isinstance(wert, int):
        return ((wert >> 16) & 255, (wert >> 8) & 255, wert & 255)
    text = str(wert).strip().strip('"')
    if text.lower() in FARBNAMEN:
        return FARBNAMEN[text.lower()]
    text = text.replace("#", "0x")
    try:
        return farbe(int(text, 16), standard)
    except ValueError:
        return standard


def deckkraft(wert, standard=255):
    if wert is None:
        return standard
    text = str(wert).upper()
    if text == "TRANSP":
        return 0
    if text == "COVER":
        return 255
    if text.endswith("%"):
        return int(float(text[:-1]) * 2.55)
    try:
        zahl = float(text)
        return int(zahl * 255) if zahl <= 1 else int(zahl)
    except ValueError:
        return standard


def zahl(wert, standard=0):
    if wert is None:
        return standard
    if isinstance(wert, (int, float)):
        return wert
    text = str(wert).strip().lower()
    if text.endswith("px"):
        text = text[:-2]
    try:
        return float(text)
    except ValueError:
        return standard


def text_wert(wert) -> str:
    text = "" if wert is None else str(wert)
    return re.sub(r"\\U([0-9A-Fa-f]{8})", lambda m: chr(int(m.group(1), 16)), text)


# ---------------------------------------------------------------- Schriften
class Schriften:
    def __init__(self, konfig: dict, zuordnung: dict[str, str]):
        self.def_ = {}
        for f in als_liste(konfig.get("font")):
            datei = f.get("file")
            if isinstance(datei, dict):
                datei = datei.get("path") or datei.get("url") or datei.get("family") or ""
            self.def_[str(f.get("id"))] = (str(datei), int(f.get("size", 20)))
        self.zuordnung = zuordnung
        self.cache = {}

    def hole(self, font_id) -> ImageFont.FreeTypeFont:
        datei, groesse = self.def_.get(str(font_id), ("", 20))
        if font_id and str(font_id).startswith("montserrat_"):
            groesse = int(str(font_id).split("_")[1])
        pfad = None
        for name, p in self.zuordnung.items():
            if name.lower() in datei.lower():
                pfad = p
        schluessel = (pfad, groesse)
        if schluessel not in self.cache:
            try:
                self.cache[schluessel] = ImageFont.truetype(pfad or "DejaVuSans.ttf", groesse * SKAL)
            except OSError:
                self.cache[schluessel] = ImageFont.load_default(groesse * SKAL)
        return self.cache[schluessel]


# Ersatz-Symbole für MDI-Zeichen, falls die Icon-Schrift fehlt (Einheiten: 0..1 im Symbolquadrat)
ERSATZ_SYMBOLE = {
    0xF040A: [[(0.25, 0.15), (0.85, 0.5), (0.25, 0.85)]],                                   # play
    0xF03E4: [[(0.25, 0.15), (0.42, 0.15), (0.42, 0.85), (0.25, 0.85)],
              [(0.58, 0.15), (0.75, 0.15), (0.75, 0.85), (0.58, 0.85)]],                    # pause
    0xF04AD: [[(0.2, 0.15), (0.65, 0.5), (0.2, 0.85)], [(0.68, 0.15), (0.8, 0.15), (0.8, 0.85), (0.68, 0.85)]],
    0xF04AE: [[(0.8, 0.15), (0.35, 0.5), (0.8, 0.85)], [(0.2, 0.15), (0.32, 0.15), (0.32, 0.85), (0.2, 0.85)]],
    0xF04DB: [[(0.22, 0.22), (0.78, 0.22), (0.78, 0.78), (0.22, 0.78)]],                    # stop
}


# ---------------------------------------------------------------- Zeichnen
WIDGET_TYPEN = {"obj", "button", "label", "bar", "slider", "image", "line", "arc", "spinner", "textarea",
                "dropdown", "roller", "switch", "checkbox", "led", "meter", "canvas", "buttonmatrix"}


class Maler:
    def __init__(self, konfig, schriften, zeige, texte, bilder):
        lv = konfig["lvgl"]
        self.stile = {str(s["id"]): s for s in als_liste(lv.get("style_definitions"))}
        self.schriften = schriften
        self.zeige = set(zeige)
        self.texte = texte
        self.bilder = bilder
        self.img = None
        self.d = None

    def eigenschaften(self, w: dict) -> dict:
        e = {}
        for sid in als_liste(w.get("styles")):
            e.update({k: v for k, v in self.stile.get(str(sid), {}).items() if k != "id"})
        e.update(w)
        return e

    def pads(self, e):
        alle = zahl(e.get("pad_all"), LV_PAD_STD)
        return (zahl(e.get("pad_left"), alle), zahl(e.get("pad_top"), alle),
                zahl(e.get("pad_right"), alle), zahl(e.get("pad_bottom"), alle))

    def textgroesse(self, e):
        font = self.schriften.hole(e.get("text_font"))
        text = self.texte.get(str(e.get("id")), text_wert(e.get("text")))
        if not text:
            return 0, int(font.size / SKAL)
        l, t, r, b = self.d.textbbox((0, 0), text, font=font)
        if r == l and len(text) == 1 and ord(text) in ERSATZ_SYMBOLE:
            return int(font.size / SKAL), int(font.size / SKAL)
        asc, desc = font.getmetrics()
        return int((r - l) / SKAL) + 1, int(max(asc + desc, b) / SKAL)

    def position(self, typ, e, eltern):
        px, py, pw, ph = eltern
        if typ == "label":
            tw, th = self.textgroesse(e)
            pl, pt, pr, pb = self.pads(e)
            tw, th = tw + pl + pr, th + pt + pb
            w = zahl(e.get("width"), tw) if str(e.get("width", "")).upper() != "SIZE_CONTENT" else tw
            h = zahl(e.get("height"), th) if str(e.get("height", "")).upper() != "SIZE_CONTENT" else th
        else:
            w, h = zahl(e.get("width"), 100), zahl(e.get("height"), 40 if typ != "image" else 100)
            if typ == "image" and "width" not in e:
                bild = self.bild_fuer(e)
                if bild:
                    w, h = bild.size
        x, y = zahl(e.get("x")), zahl(e.get("y"))
        ausr = str(e.get("align", "TOP_LEFT")).upper()
        if "LEFT" in ausr:
            ax = 0
        elif "RIGHT" in ausr:
            ax = pw - w
        else:
            ax = (pw - w) / 2
        if "TOP" in ausr:
            ay = 0
        elif "BOTTOM" in ausr:
            ay = ph - h
        else:
            ay = (ph - h) / 2
        if ausr in ("LEFT_MID", "RIGHT_MID"):
            ay = (ph - h) / 2
        if ausr in ("TOP_MID", "BOTTOM_MID"):
            ax = (pw - w) / 2
        return px + ax + x, py + ay + y, w, h

    def bild_fuer(self, e):
        quelle = str(e.get("src", ""))
        if quelle in self.bilder:
            return self.bilder[quelle]
        return None

    def kasten(self, x, y, w, h, e, standard_bg=None):
        r = min(zahl(e.get("radius"), 0), min(w, h) / 2)
        bg_opa = deckkraft(e.get("bg_opa"), 255 if (e.get("bg_color") is not None or standard_bg) else 0)
        bw = zahl(e.get("border_width"), 0)
        box = [x * SKAL, y * SKAL, (x + w) * SKAL - 1, (y + h) * SKAL - 1]
        if bg_opa:
            c = farbe(e.get("bg_color"), standard_bg or (255, 255, 255))
            self.schicht(lambda d: d.rounded_rectangle(box, radius=r * SKAL, fill=c + (bg_opa,)))
        if bw:
            c = farbe(e.get("border_color"), (128, 128, 128))
            self.schicht(lambda d: d.rounded_rectangle(box, radius=r * SKAL, outline=c + (255,),
                                                       width=int(bw * SKAL)))

    def schicht(self, zeichne):
        lage = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        zeichne(ImageDraw.Draw(lage))
        self.img.alpha_composite(lage)

    def widgets(self, liste, eltern):
        for eintrag in als_liste(liste):
            if not isinstance(eintrag, dict):
                continue
            for typ, w in eintrag.items():
                if typ in WIDGET_TYPEN and isinstance(w, dict):
                    self.widget(typ, w, eltern)

    def widget(self, typ, w, eltern):
        e = self.eigenschaften(w)
        if str(e.get("hidden", "false")).lower() == "true" and str(e.get("id")) not in self.zeige:
            return
        x, y, bw_, bh = self.position(typ, e, eltern)
        if typ in ("obj", "button", "textarea", "dropdown", "roller"):
            std = (33, 150, 243) if typ == "button" else None
            self.kasten(x, y, bw_, bh, e, std)
        elif typ in ("bar", "slider"):
            self.kasten(x, y, bw_, bh, {**e, "bg_color": e.get("bg_color", 0x444444)}, (68, 68, 68))
            ind = {**e.get("indicator", {})} if isinstance(e.get("indicator"), dict) else {}
            mi, ma = zahl(e.get("min_value"), 0), zahl(e.get("max_value"), 100)
            wert = zahl(self.texte.get(str(e.get("id")), e.get("value")), mi)
            anteil = 0 if ma == mi else max(0.0, min(1.0, (wert - mi) / (ma - mi)))
            if anteil:
                ind.setdefault("bg_color", 0x2196F3)
                ind.setdefault("radius", e.get("radius", 0))
                if bh > bw_:
                    hh = bh * anteil
                    self.kasten(x, y + bh - hh, bw_, hh, ind)
                else:
                    self.kasten(x, y, bw_ * anteil, bh, ind)
        elif typ == "image":
            bild = self.bild_fuer(e)
            if bild:
                bild = bild.resize((int(bw_ * SKAL), int(bh * SKAL)))
                self.img.alpha_composite(bild.convert("RGBA"), (int(x * SKAL), int(y * SKAL)))
            else:
                self.kasten(x, y, bw_, bh, {"bg_color": 0x303040, "border_width": 1, "border_color": 0x808080})
        elif typ == "line":
            punkte = [(float(str(p).split(",")[0]) + x, float(str(p).split(",")[1]) + y)
                      for p in als_liste(e.get("points"))]
            if len(punkte) > 1:
                c = farbe(e.get("line_color"), (128, 128, 128))
                self.schicht(lambda d: d.line([(a * SKAL, b * SKAL) for a, b in punkte], fill=c + (255,),
                                              width=int(zahl(e.get("line_width"), 2) * SKAL)))
        if typ == "label":
            text = self.texte.get(str(e.get("id")), text_wert(e.get("text")))
            if text:
                font = self.schriften.hole(e.get("text_font"))
                c = farbe(e.get("text_color"), (255, 255, 255))
                tw, _ = self.textgroesse(e)
                pl, pt, pr, pb = self.pads(e)
                iw = bw_ - pl - pr
                ausr = str(e.get("text_align", "LEFT")).upper()
                tx = x + pl + (iw - tw if ausr == "RIGHT" else (iw - tw) / 2 if ausr == "CENTER" else 0)
                links, oben = x, y
                rechts, unten = x + bw_, y + bh
                lage = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
                zd = ImageDraw.Draw(lage)
                code = ord(text[0])
                if len(text) == 1 and code in ERSATZ_SYMBOLE and zd.textbbox((0, 0), text, font=font)[2] == 0:
                    g = font.size / SKAL
                    ox, oy = x + (bw_ - g) / 2, y + (bh - g) / 2
                    for poly in ERSATZ_SYMBOLE[code]:
                        zd.polygon([((ox + u * g) * SKAL, (oy + v * g) * SKAL) for u, v in poly], fill=c + (255,))
                else:
                    zd.text((tx * SKAL, (y + pt) * SKAL), text, font=font, fill=c + (255,))
                maske = Image.new("L", self.img.size, 0)
                ImageDraw.Draw(maske).rectangle([links * SKAL, oben * SKAL, rechts * SKAL, unten * SKAL], fill=255)
                lage.putalpha(Image.composite(lage.getchannel("A"), Image.new("L", self.img.size, 0), maske))
                self.img.alpha_composite(lage)
        # Kinder: relativ zur Innenfläche (Rand + Abstand abgezogen)
        if "widgets" in e and typ != "label":
            pl, pt, pr, pb = self.pads(e)
            rand = zahl(e.get("border_width"), 0)
            innen = (x + pl + rand, y + pt + rand, bw_ - pl - pr - 2 * rand, bh - pt - pb - 2 * rand)
            self.widgets(e["widgets"], innen)

    def seite(self, konfig, seite_id, breite, hoehe):
        lv = konfig["lvgl"]
        seiten = {str(p.get("id")): p for p in als_liste(lv.get("pages"))}
        if seite_id not in seiten:
            sys.exit(f"Seite {seite_id} nicht gefunden: {', '.join(seiten)}")
        p = self.eigenschaften(seiten[seite_id])
        self.img = Image.new("RGBA", (breite * SKAL, hoehe * SKAL), farbe(p.get("bg_color"), (0, 0, 0)) + (255,))
        self.d = ImageDraw.Draw(self.img)
        pl, pt, pr, pb = self.pads(p)
        self.widgets(p.get("widgets"), (pl, pt, breite - pl - pr, hoehe - pt - pb))
        top = lv.get("top_layer")
        if isinstance(top, dict):
            self.widgets(top.get("widgets"), (0, 0, breite, hoehe))
        return self.img.resize((breite, hoehe), Image.LANCZOS).convert("RGB")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("geraet", type=Path)
    ap.add_argument("seite")
    ap.add_argument("ausgabe", type=Path)
    ap.add_argument("--secrets", type=Path)
    ap.add_argument("--groesse", default="1024x600")
    ap.add_argument("--zeige", action="append", default=[], help="versteckte Widget-ID trotzdem zeigen")
    ap.add_argument("--text", action="append", default=[], help="ID=Text bzw. ID=Wert (Label/Balken)")
    ap.add_argument("--bild", action="append", default=[], help="Bild-ID=Datei (z. B. Albumcover)")
    ap.add_argument("--schrift", action="append", default=[], help="Teil des Font-Namens=TTF-Datei")
    a = ap.parse_args()

    konfig = lade_konfig(a.geraet.resolve(), a.secrets.resolve() if a.secrets else None)
    texte = dict(t.split("=", 1) for t in a.text)
    bilder = {k: Image.open(v) for k, v in (b.split("=", 1) for b in a.bild)}
    schriften = Schriften(konfig, dict(s.split("=", 1) for s in a.schrift))
    breite, hoehe = (int(v) for v in a.groesse.lower().split("x"))
    Maler(konfig, schriften, a.zeige, texte, bilder).seite(konfig, a.seite, breite, hoehe).save(a.ausgabe)
    print(a.ausgabe)


if __name__ == "__main__":
    main()
