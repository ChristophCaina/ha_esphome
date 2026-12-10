#!/usr/bin/env python3
"""Erzeugt LCARS-artige Hintergründe (320×240 Box3, 480×320 Freenove, 1024×600 P4 7") für alle Seiten.

  python3 tools/enterprise/make_lcars_bg.py   ->  esphome/projects/enterprise/img/box3_bg_*.png + 480x320_bg_*.png (je normal + _red)

Feste Bereiche (passen zu esphome/projects/enterprise/ui_320x240.yaml):
  - Inhalt (Tasten/Regler):     x 52–316, y 24–206  -> schwarz
  - Titel oben:                 x 146–296, y 0–22   -> schwarz (Text kommt von LVGL)
  - Statuszeile unten:          x 52–316, y 212–238 -> heller Balken (schwarzer Text von LVGL)
  - Tippflächen links:          x 0–48 (Seitenleiste)
Eigene Gestaltung, nur im LCARS-Stil – keine Kopie von Originalgrafiken.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, S = 320, 240, 4          # Zielgröße (wird pro Durchlauf gesetzt), Supersampling
BLACK = (0, 0, 0)
HERE = Path(__file__).resolve().parents[2] / "esphome" / "projects" / "enterprise" / "img"   # Ausgabe: esphome/projects/enterprise/img/
# Entworfen wird immer im 320×240-Raster. Für größere Displays (480×320) wird skaliert
# (k = H/240) und alles rechts der Mitte rechtsbündig, alles unterhalb unten-bündig
# verankert – Balken strecken sich so automatisch in die Breite.
K = 1.0
# 1024 × 600 (P4-Displays): kleinerer Maßstab als „volle Höhe“ (600/240 = 2,5) – auf 7–9" wirkte
# alles zu groß. Inhalt (bis Raster-y YB) wird gleichmäßig skaliert, Statuszeile/unterer Winkel
# sind unten verankert; der Rest dazwischen bleibt schwarz. make_ui_1024.py nutzt dieselben Werte.
K_1024 = 2.0
YB = 206                      # Raster-y: bis hier oben verankert, darunter unten verankert


def setup(w, h):
    global W, H, K
    W, H = w, h
    K = K_1024 if (w, h) == (1024, 600) else h / 240


def mx(x):
    return x * K if x <= 160 else W - (320 - x) * K


def my(y):
    return y * K if y <= YB else H - (240 - y) * K


def ui_x(x):
    """480er-UI-x -> 1024er-x (wie make_ui_1024.py): Seitenleiste gleichmäßig, Inhalt linear gestreckt."""
    k = K_1024 / (320 / 240)
    return x * k if x <= 64 else 64 * k + (x - 64) * (1024 - 64 * k) / (480 - 64)


def ui_y(y):
    """480er-UI-y -> 1024er-y (wie make_ui_1024.py): oben verankert bis YB, darunter unten verankert."""
    r = y * 240 / 320
    return my(r)


def font(px):
    for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
              "/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf"]:
        try:
            return ImageFont.truetype(f, round(px * K * S))
        except OSError:
            continue
    return ImageFont.load_default()


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), BLACK)
        self.d = ImageDraw.Draw(self.img)

    def rect(self, x0, y0, x1, y1, c, r=0):
        box = [mx(x0) * S, my(y0) * S, mx(x1) * S - 1, my(y1) * S - 1]
        if r:
            self.d.rounded_rectangle(box, radius=r * K * S, fill=c)
        else:
            self.d.rectangle(box, fill=c)

    def pill(self, x0, y0, x1, y1, c):
        self.rect(x0, y0, x1, y1, c, r=(y1 - y0) // 2)

    def ell(self, x0, y0, x1, y1, c):
        self.d.ellipse([mx(x0) * S, my(y0) * S, mx(x1) * S, my(y1) * S], fill=c)

    def pie(self, x0, y0, x1, y1, a0, a1, c):
        self.d.pieslice([mx(x0) * S, my(y0) * S, mx(x1) * S, my(y1) * S], a0, a1, fill=c)

    def elbow(self, side_w, bar_h, x_end, y_end, c, top=True, r_out=18, r_in=8):
        """LCARS-Winkel: Seitenleiste links + Balken oben (top) bzw. unten (not top)."""
        if top:
            self.rect(0, 0, x_end, bar_h, c)
            self.rect(0, 0, side_w, y_end, c)
            self.rect(0, 0, r_out, r_out, BLACK)
            self.pie(0, 0, 2 * r_out, 2 * r_out, 180, 270, c)
            self.rect(side_w, bar_h, side_w + r_in, bar_h + r_in, c)
            self.ell(side_w, bar_h, side_w + 2 * r_in, bar_h + 2 * r_in, BLACK)
        else:
            self.rect(0, 240 - bar_h, x_end, 240, c)
            self.rect(0, y_end, side_w, 240, c)
            self.rect(0, 240 - r_out, r_out, 240, BLACK)
            self.pie(0, 240 - 2 * r_out, 2 * r_out, 240, 90, 180, c)
            self.rect(side_w, 240 - bar_h - r_in, side_w + r_in, 240 - bar_h, c)
            self.ell(side_w, 240 - bar_h - 2 * r_in, side_w + 2 * r_in, 240 - bar_h, BLACK)

    def text(self, x, y, t, c, px=7):
        self.d.text((mx(x) * S, my(y) * S), t, font=font(px), fill=c)

    def save(self, name):
        if W == 1024 and "_red" in name:
            return                     # 1024×600: Alarm-Rot per Filter-Ebene statt eigener Bilder
        if W != 320:
            name = name.replace("box3_", f"{W}x{H}_")
        self.img.resize((W, H), Image.LANCZOS).save(HERE / name)
        print("geschrieben:", name)


def endcap(cv, x0, y0, x1, y1, c):
    """Abschlusskappe rechts (halbrund)."""
    cv.rect(x0, y0, x1, y1, c, r=(y1 - y0) // 2)
    cv.rect(x0, y0, x0 + (y1 - y0) // 2, y1, c)


# ---------------------------------------------------------------------------
#  Seite 2 – Beleuchtung: „Operations“-Konsole, Gold/Pfirsich, feine Segmente
# ---------------------------------------------------------------------------
def lights(p):
    cv = Canvas()
    # oberer Winkel
    cv.elbow(46, 20, 140, 62, p["a"])
    endcap(cv, 300, 0, 316, 20, p["a"])
    # Seitenleiste: viele schmale Segmente mit Kennziffern
    segs = [(64, 84, p["b"], "21-08"), (86, 98, p["c"], "34"), (100, 126, p["d"], "47-112"),
            (128, 140, p["c"], "03"), (142, 168, p["b"], "1701"), (170, 182, p["e"], "88")]
    for y0, y1, c, t in segs:
        cv.rect(0, y0, 46, y1, c)
        cv.text(3, y1 - 9, t, BLACK, 6)
    # unterer Winkel + Statusbalken
    # Balkenoberkante = Statusbalken-Oberkante (212), damit die Hohlkehle sauber anschließt
    cv.elbow(46, 28, 316, 186, p["a"], top=False, r_in=4)
    cv.rect(50, 212, 52, 240, BLACK)             # Trennfuge Winkel | Statusbalken
    cv.rect(52, 212, 316, 240, p["f"])           # Statusbalken (hell)
    # kleine Akzente im Statusbalken
    cv.rect(220, 212, 223, 240, BLACK)
    cv.rect(256, 212, 259, 240, BLACK)
    cv.save(p["name"])


# ---------------------------------------------------------------------------
#  Seite 3 – Energie: „Maschinenraum“-Konsole, Rot/Blau, Leistungsbalken
# ---------------------------------------------------------------------------
def energy(p):
    cv = Canvas()
    # oberer Winkel, Balken in Segmenten
    cv.elbow(40, 16, 60, 70, p["a"])
    cv.rect(62, 0, 100, 16, p["b"])
    cv.rect(102, 0, 140, 16, p["c"])
    endcap(cv, 300, 0, 316, 16, p["b"])
    # Seitenleiste: Leistungsanzeige (Balken unterschiedlicher Länge)
    y = 74
    for i, frac in enumerate([1.0, 0.85, 0.7, 0.9, 0.55, 0.8, 0.95, 0.6, 0.75]):
        c = p["d"] if i % 3 else p["e"]
        cv.rect(0, y, int(40 * frac), y + 10, c)
        y += 13
    cv.text(2, 192, "EPS", p["e"], 7)
    # unterer Winkel + Statusbalken
    cv.elbow(40, 28, 316, 200, p["a"], top=False, r_out=14, r_in=4)
    cv.rect(44, 212, 46, 240, BLACK)             # Trennfugen
    cv.rect(50, 212, 52, 240, BLACK)
    cv.rect(52, 212, 316, 240, p["f"])
    cv.rect(224, 212, 228, 240, BLACK)
    cv.rect(256, 212, 260, 240, BLACK)
    cv.save(p["name"])


# ---------------------------------------------------------------------------
#  Seite 4 – Steuerung („Conn“): Steuerkreuz im Kreis, Gold/Lavendel
#  Kreis: Mitte (CX, CY), Radius CR; Kreuzarme ARM breit. Muss zu ui_320x240.yaml passen.
# ---------------------------------------------------------------------------
CX, CY, CR, ARM, GAP = 142, 115, 86, 30, 4


def conn_geometry():
    """Steuerkreuz in Pixeln für die aktuelle Größe: Mitte, Radius, Arm, Fuge, Spitze."""
    # 1024: Mitte gleichmäßig skaliert (my ist dort unten verankert), sonst wie bisher
    cy = (29 + 201) / 2 * K if (W, H) == (1024, 600) else (my(29) + my(201)) / 2
    return dict(cx=mx(CX), cy=cy, r=CR * K, arm=ARM * K, gap=GAP * K, tip=24 * K)


def conn(p):
    from PIL import ImageChops
    cv = Canvas()
    d = cv.d
    cv.elbow(46, 18, 130, 60, p["a"])
    endcap(cv, 300, 0, 316, 18, p["a"])
    for y0, y1, c, t in [(64, 96, p["c"], "CONN"), (98, 110, p["b"], "07"), (112, 150, p["d"], "74-205"),
                         (152, 164, p["b"], "1701"), (166, 182, p["e"], "D")]:
        cv.rect(0, y0, 46, y1, c)
        cv.text(3, y1 - 9, t, BLACK, 6)
    cv.elbow(46, 28, 316, 186, p["a"], top=False, r_in=4)
    cv.rect(50, 212, 52, 240, BLACK)
    cv.rect(52, 212, 316, 240, p["f"])
    cv.rect(230, 212, 233, 240, BLACK)

    g = conn_geometry()
    cx, cy, cr, a, gp, tip = g["cx"], g["cy"], g["r"], g["arm"] / 2, g["gap"], g["tip"]
    P = lambda v: v * S
    def R(x0, y0, x1, y1, c):
        d.rectangle([P(x0), P(y0), P(x1) - 1, P(y1) - 1], fill=c)
    d.ellipse([P(cx - cr), P(cy - cr), P(cx + cr), P(cy + cr)], fill=p["q"])
    h = a + gp
    R(cx - h, cy - cr - 1, cx + h, cy + cr + 1, BLACK)
    R(cx - cr - 1, cy - h, cx + cr + 1, cy + h, BLACK)
    arms = Image.new("L", cv.img.size, 0)
    ad = ImageDraw.Draw(arms)
    ad.rectangle([P(cx - a), P(cy - cr), P(cx + a), P(cy + cr)], fill=255)
    ad.rectangle([P(cx - cr), P(cy - a), P(cx + cr), P(cy + a)], fill=255)
    m = Image.new("L", cv.img.size, 0)
    ImageDraw.Draw(m).ellipse([P(cx - cr), P(cy - cr), P(cx + cr), P(cy + cr)], fill=255)
    cv.img.paste(Image.new("RGB", cv.img.size, p["x"]), (0, 0), ImageChops.multiply(arms, m))
    for x0, y0, x1, y1 in [(cx - a, cy - cr + tip, cx + a, cy - cr + tip + gp),
                           (cx - a, cy + cr - tip - gp, cx + a, cy + cr - tip),
                           (cx - cr + tip, cy - a, cx - cr + tip + gp, cy + a),
                           (cx + cr - tip - gp, cy - a, cx + cr - tip, cy + a)]:
        R(x0, y0, x1, y1, BLACK)
    for k in (36, 44, 52):
        R(cx - a, cy - k * K, cx + a, cy - k * K + 1.5 * K, BLACK)
    R(cx - a, cy + 40 * K, cx + a, cy + 41.5 * K, BLACK)
    t, o = 6 * K, 7 * K
    def tri(pts):
        d.polygon([(P(x), P(y)) for x, y in pts], fill=BLACK)
    tri([(cx, cy - cr + o), (cx - t, cy - cr + o + t), (cx + t, cy - cr + o + t)])
    tri([(cx, cy + cr - o), (cx - t, cy + cr - o - t), (cx + t, cy + cr - o - t)])
    tri([(cx - cr + o, cy), (cx - cr + o + t, cy - t), (cx - cr + o + t, cy + t)])
    tri([(cx + cr - o, cy), (cx + cr - o - t, cy - t), (cx + cr - o - t, cy + t)])
    rr = 9 * K
    d.ellipse([P(cx - rr), P(cy - rr), P(cx + rr), P(cy + rr)], outline=BLACK, width=round(2 * K * S))
    cv.save(p["name"])


# ---------------------------------------------------------------------------
#  Seite 4 – Schiff: ruhige Konsole, Lavendel/Blau, Blockleiste mit Kennungen
# ---------------------------------------------------------------------------
def ship(p):
    cv = Canvas()
    cv.elbow(46, 18, 96, 66, p["a"])
    cv.rect(98, 0, 136, 18, p["b"])
    endcap(cv, 300, 0, 316, 18, p["c"])
    y = 70
    for h, c, t in [(22, p["b"], "DECK 8"), (10, p["d"], ""), (30, p["c"], "TR-3"), (10, p["e"], ""),
                    (24, p["b"], "COMM"), (12, p["d"], "")]:
        cv.rect(0, y, 46, y + h, c)
        if t:
            cv.text(3, y + h - 9, t, BLACK, 6)
        y += h + 3
    cv.elbow(46, 28, 316, 186, p["a"], top=False, r_in=4)
    cv.rect(50, 212, 52, 240, BLACK)
    cv.rect(52, 212, 316, 240, p["f"])
    cv.rect(206, 212, 209, 240, BLACK)
    cv.rect(240, 212, 243, 240, BLACK)
    cv.save(p["name"])


# ---------------------------------------------------------------------------
#  Seite 5 – Medien: „Kommunikation“-Konsole, Blau/Lavendel, Subraum-Kennungen
# ---------------------------------------------------------------------------
def media(p):
    cv = Canvas()
    cv.elbow(46, 18, 112, 58, p["a"])
    cv.rect(114, 0, 140, 18, p["b"])
    endcap(cv, 300, 0, 316, 18, p["a"])
    y = 62
    for h, c, t in [(30, p["c"], "COMM"), (10, p["b"], ""), (22, p["d"], "SUB 47"), (12, p["e"], ""),
                    (30, p["b"], "1701-D"), (10, p["c"], "")]:
        cv.rect(0, y, 46, y + h, c)
        if t:
            cv.text(3, y + h - 9, t, BLACK, 6)
        y += h + 3
    cv.elbow(46, 28, 316, 186, p["a"], top=False, r_in=4)
    cv.rect(50, 212, 52, 240, BLACK)
    cv.rect(52, 212, 316, 240, p["f"])
    cv.rect(214, 212, 217, 240, BLACK)
    cv.rect(248, 212, 251, 240, BLACK)
    cv.save(p["name"])


# ---------------------------------------------------------------------------
#  Seite 6 – Hauptschirm: „Bibliothekscomputer“, Orange/Beige, Archiv-Kennungen
# ---------------------------------------------------------------------------
def screen_geometry():
    """Bildfeld + Textspalte in echten Pixeln – passend zu screen_page in den UI-Dateien
    (1024: wie make_ui_1024.py die 480er-Werte umrechnet)."""
    if W == 320:
        return dict(f=(52, 26, 192, 132), bar=(308, 26, 314, 132))
    if W == 480:
        return dict(f=(70, 36, 298, 208), bar=(466, 36, 474, 208))
    return dict(f=(ui_x(70), ui_y(36), ui_x(298), ui_y(208)), bar=(ui_x(466), ui_y(36), ui_x(474), ui_y(208)))


def screen(p):
    cv = Canvas()
    # oberer Winkel kurz, danach drei Blöcke (anders als Medien: kein langer Balken)
    cv.elbow(46, 18, 84, 58, p["a"])
    cv.rect(86, 0, 92, 18, p["c"])
    cv.rect(94, 0, 128, 18, p["b"])
    cv.rect(130, 0, 138, 18, p["d"])
    endcap(cv, 300, 0, 316, 18, p["a"])
    y = 62
    for h, c, t in [(22, p["b"], "LIB"), (8, p["c"], ""), (30, p["d"], "ARCH 12"), (14, p["e"], "4-7"),
                    (8, p["c"], ""), (26, p["b"], "MEM")]:
        cv.rect(0, y, 46, y + h, c)
        if t:
            cv.text(3, y + h - 9, t, BLACK, 6)
        y += h + 3
    cv.elbow(46, 28, 316, 186, p["a"], top=False, r_in=4)
    cv.rect(50, 212, 52, 240, BLACK)
    cv.rect(52, 212, 316, 240, p["f"])
    cv.rect(190, 212, 193, 240, BLACK)
    cv.rect(206, 212, 209, 240, BLACK)
    cv.rect(262, 212, 265, 240, BLACK)
    # --- Hauptschirm-Elemente in echten Pixeln ---
    g = screen_geometry()
    k = H / 240

    def R(x0, y0, x1, y1, c, r=0):
        box = [x0 * S, y0 * S, x1 * S - 1, y1 * S - 1]
        if r:
            cv.d.rounded_rectangle(box, radius=r * S, fill=c)
        else:
            cv.d.rectangle(box, fill=c)
    # Klammern an den vier Ecken des Bildfelds
    x0, y0, x1, y1 = g["f"]
    o, t, L = 3 * k, 3 * k, 16 * k
    for cx, cy, sx, sy in [(x0 - o, y0 - o, 1, 1), (x1 + o, y0 - o, -1, 1),
                           (x0 - o, y1 + o, 1, -1), (x1 + o, y1 + o, -1, -1)]:
        R(min(cx, cx + sx * L), min(cy, cy + sy * t), max(cx, cx + sx * L), max(cy, cy + sy * t), p["a"])
        R(min(cx, cx + sx * t), min(cy, cy + sy * L), max(cx, cx + sx * t), max(cy, cy + sy * L), p["a"])
    # kleine Kennung unter der linken unteren Klammer
    # senkrechte Segmentleiste rechts neben dem Text
    bx0, by0, bx1, by1 = g["bar"]
    segs = [(0.10, p["a"]), (0.22, p["c"]), (0.08, p["e"]), (0.30, p["b"]), (0.12, p["d"]), (0.18, p["c"])]
    gap = 2 * k
    y = by0
    for frac, c in segs:
        h = (by1 - by0 - gap * (len(segs) - 1)) * frac
        R(bx0, y, bx1, y + h, c, r=(bx1 - bx0) / 2 if c is segs[0][1] else 0)
        y += h + gap
    cv.save(p["name"])


# ---------------------------------------------------------------------------
#  Seite 6 – Taktik/Waffenkonsole: Rost/Gold, Trennleiste zwischen vorn und achtern
# ---------------------------------------------------------------------------
def weapons_geometry():
    """Trennleiste zwischen den Spalten VORN | ACHTERN in echten Pixeln (passend zu weapons_page)."""
    if W == 320:
        return (181, 26, 185, 136)
    if W == 480:
        return (270, 36, 276, 200)
    return (ui_x(269), ui_y(36), ui_x(277), ui_y(200))


def weapons(p):
    cv = Canvas()
    cv.elbow(46, 18, 104, 58, p["a"])
    cv.rect(106, 0, 116, 18, p["d"])
    cv.rect(118, 0, 140, 18, p["b"])
    endcap(cv, 300, 0, 316, 18, p["a"])
    y = 62
    for h, c, t in [(26, p["b"], "TAKT"), (10, p["d"], ""), (24, p["c"], "PHOT"), (12, p["e"], ""),
                    (28, p["b"], "TYP VI"), (8, p["d"], "")]:
        cv.rect(0, y, 46, y + h, c)
        if t:
            cv.text(3, y + h - 9, t, BLACK, 6)
        y += h + 3
    cv.elbow(46, 28, 316, 186, p["a"], top=False, r_in=4)
    cv.rect(50, 212, 52, 240, BLACK)
    cv.rect(52, 212, 316, 240, p["f"])
    cv.rect(170, 212, 173, 240, BLACK)
    cv.rect(236, 212, 239, 240, BLACK)
    # Trennleiste zwischen den Rampen (Segmente)
    x0, y0, x1, y1 = weapons_geometry()
    gap = 2 * H / 240
    y = y0
    for frac, c in [(0.18, p["d"]), (0.40, p["b"]), (0.12, p["c"]), (0.30, p["a"])]:
        h = (y1 - y0 - gap * 3) * frac
        cv.d.rectangle([x0 * S, y * S, x1 * S - 1, (y + h) * S - 1], fill=c)
        y += h + gap
    cv.save(p["name"])


def render_all():
    gold = dict(a=(255, 204, 102), b=(255, 153, 102), c=(204, 153, 102), d=(255, 204, 153),
                e=(204, 102, 51), f=(255, 221, 153))
    red = dict(a=(204, 51, 51), b=(255, 85, 85), c=(153, 34, 34), d=(255, 120, 120),
               e=(120, 20, 20), f=(255, 140, 140))
    eng = dict(a=(204, 102, 102), b=(153, 153, 204), c=(102, 136, 204), d=(153, 153, 255),
               e=(204, 153, 204), f=(204, 170, 204))
    lights(dict(gold, name="box3_bg_lights.png"))
    lights(dict(red, name="box3_bg_lights_red.png"))
    energy(dict(eng, name="box3_bg_energy.png"))
    energy(dict(red, name="box3_bg_energy_red.png"))
    conn(dict(gold, q=(255, 204, 102), x=(153, 153, 204), name="box3_bg_conn.png"))
    conn(dict(red, q=(204, 51, 51), x=(255, 140, 140), name="box3_bg_conn_red.png"))
    lav = dict(a=(153, 153, 204), b=(204, 153, 204), c=(255, 153, 102), d=(187, 187, 238),
               e=(102, 85, 136), f=(204, 204, 238))
    ship(dict(lav, name="box3_bg_ship.png"))
    ship(dict(red, name="box3_bg_ship_red.png"))
    comm = dict(a=(153, 153, 255), b=(204, 153, 204), c=(255, 204, 153), d=(102, 136, 204),
                e=(255, 153, 102), f=(204, 204, 255))
    media(dict(comm, name="box3_bg_media.png"))
    media(dict(red, name="box3_bg_media_red.png"))
    lib = dict(a=(255, 153, 51), b=(204, 153, 102), c=(255, 204, 153), d=(204, 102, 51),
               e=(153, 153, 204), f=(255, 221, 170))
    screen(dict(lib, name="box3_bg_screen.png"))
    screen(dict(red, name="box3_bg_screen_red.png"))
    tac = dict(a=(204, 102, 51), b=(255, 153, 102), c=(204, 153, 204), d=(255, 204, 102),
               e=(153, 102, 153), f=(255, 187, 136))
    weapons(dict(tac, name="box3_bg_weapons.png"))
    weapons(dict(red, name="box3_bg_weapons_red.png"))


if __name__ == "__main__":
    # 1024×600 (CrowPanel) zeichnet LVGL selbst (projects/enterprise/ui_1024x600.yaml) – keine Hintergrundbilder mehr.
    # Alte 1024er-Bilder: esphome/archived/ui1024_alt/
    for size in ((320, 240), (480, 320)):
        setup(*size)
        render_all()
        if size[0] != 320:
            print("Steuerkreuz", size, {k: round(v, 1) for k, v in conn_geometry().items()})
