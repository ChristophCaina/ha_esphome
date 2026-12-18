"""Display-Rahmen v4 für das CrowPanel 9" – Maße aus der STEP-Datei von Elecrow
(ESP32-P4-9_0-inch-20251230.stp, Koordinaten: Modulmitte = Mitte der Schraublöcher).

Einbau von HINTEN:
  - Glas und Panel stecken von hinten durch den Holzausschnitt (Ausschnitt = Glasmaß + Luft)
  - die Platine liegt an der Holzrückseite an; ihr Abstand zur Glasvorderseite ist 7,6 mm
    -> bei 7,6 mm Holz ist das Glas genau bündig
    -> dünneres Holz: der Träger gleicht automatisch aus (Distanz)
    -> dickeres Holz: hinten eine Tasche bis auf 7,6 mm Restdicke fräsen (Fläche in der Schablone)
  - der Träger hinten drückt die Platine ans Holz, vier Stifte in den Platinenlöchern richten sie aus,
    acht Schrauben halten den Träger am Holz
  - Blende vorne (optional): deckt Schnittkante und Spalt ab, hält per Magnet; Schriftleiste links

Teile: 1_traeger.stl, 2_blende.stl, 3_leiste_rahmen.stl + 3_leiste_schrift.stl, holz_schablone.svg
Koordinaten: x rechts, y oben (Frontansicht), z = 0 Glasvorderseite, +z nach hinten.
"""
import json
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely.affinity import scale, translate
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

HIER = Path(__file__).resolve().parent
OUT = HIER.parents[2] / "hardware/projects/enterprise/stl/display_halter"   # Druckdateien im Repo
SEG = 48
FONT = FontProperties(fname=str(HIER / "Antonio-Bold.ttf"))

# ---- Modul (STEP) ----------------------------------------------------------------------
GLAS_W, GLAS_H = 210.7, 126.5            # Glas + Panel, mittig
PCB_W, PCB_H = 222.7, 130.5              # Platine, mittig
PCB_Z0, PCB_Z1 = 7.6, 9.2                # Platine ab Glasvorderseite
LOECHER = [(x, y) for x in (-108.35, 108.35) for y in (-62.25, 62.25)]   # Ø 3,2
FENSTER_W, FENSTER_H = 200.1, 117.6       # sichtbare Fläche (aus der alten Front)
# STEP: Glas zeigt nach -z, von vorne gesehen ist +x also LINKS. Konstruiert wird in der Vorderansicht
# (x nach rechts, y nach oben); beim Export wird x zurückgespiegelt.
# Einbaulage: Display 180° gedreht, damit der breite schwarze Glasrand unten liegt
# (STEP-Mirror in x und Drehung heben sich in x auf: x bleibt, y kehrt sich um).
FENSTER_DX, FENSTER_DY = -1.45, 2.5       # sichtbare Fläche, Vorderansicht
BAUTEILE = [[q[0], -q[4], q[2], q[3], -q[1], q[5], q[6]]
            for q in json.loads((HIER / "crow9_bauteile.json").read_text())]
STEP_Z = 2.0                              # STEP: Glasvorderseite bei z = -2

# ---- Holz ------------------------------------------------------------------------------------
HOLZ = 8.0                                # tatsächliche Stärke, sobald bekannt
LUFT_GLAS = 0.4                           # Luft je Seite im Ausschnitt

# ---- Träger ------------------------------------------------------------------------------------
TR_RAND = 14.0                            # Flansch um die Platine
TR_T = 3.0                                # Dicke hinter der Platine
AUFLAGE = 3.0                             # so weit greift der Träger hinter den Platinenrand
LUFT_PCB = 0.3
STIFT_D = 2.9                             # Stifte durch die Platinenlöcher (Ø 3,2)
HOLZSCHRAUBE_D = 3.5
KOLLISION_LUFT = 0.6
# Bauteile, die in echt größer sind als in der STEP-Datei: (Mitte x, Mitte y in Vorderansicht, zusätzliche Luft)
# je Seite: links, rechts, unten, oben
KOLLISION_EXTRA = [(-106.5, -32.19, (1.0, 1.0, 1.0, 1.0)),  # UART3-Stecker (Test 13.12.: Träger lag auf)
                   (91.98, -55.15, (1.0, 1.0, 5.0, 1.0))]    # SD-Slot (TF) an der unteren Kante: bis zur Platinenkante frei

# ---- Blende ---------------------------------------------------------------------------------------
BLENDE_T = 4.0
RAND = 15.0                               # oben und rechts über dem Holz
RAND_UNTEN = 30.0                         # unten breiter: dahinter Platz für den Präsenzsensor
UEBERLAPP = 7.0
FUGE = 0.2                                # Luft in der Stoßfuge Blende/Leiste (vorne und unter der Zunge)
FUGE_FASE = 0.8                           # 45°-Fase an beiden Kanten vorne: Schattenfuge
LEISTE_B = 34.0                           # sichtbare Breite der Schriftleiste (inkl. Überlappung)
ZIFFER_H, R_KAPPE, SCHRIFT_VORNE = 12.0, 9.0, 0.0
STAHL_B, STAHL_T = 10.0, 1.0
STREU_SCHICHT = 0.4                       # weiße Streuschicht hinten an Schrift/Kappen (LED-Seite)
FRONT_SCHICHT = 0.6                       # durchgehende getönte Frontschicht (Dead-Front), Rest dahinter
WAND = 1.6                                # getönte Außenwand ringsum (Kante außen, Fenster, Stoßfuge): von außen kein Schwarz
STAHL_DECKEL = 0.4                        # Stahl eingeschlossen: 2 Schichten à 0,2 mm darüber (Druckpause)
STECK_D, STECK_H, STECK_LUFT = 3.0, 1.4, 0.15   # Pins Leiste -> Blende (in der Überlappung)
R_ECKE = 6.0                              # Außenecken in der Draufsicht
R_KANTE = 2.5                             # Vorderkante außen
R_FENSTER = 2.0                           # Vorderkante am Sichtfenster
MAGNET_D, MAGNET_H = 6.0, 2.0
PASSSTIFT_D, PASSSTIFT_L = 3.0, 3.0       # 2 Stifte in Bohrungen im Holz zum Ausrichten

AUS_W, AUS_H = GLAS_W + 2 * LUFT_GLAS, GLAS_H + 2 * LUFT_GLAS
X_LINKS = -AUS_W / 2 - 4.0                # Stoßfuge Blende/Leiste (4 mm Holz neben dem Ausschnitt)
B_X0, B_X1 = X_LINKS - UEBERLAPP, AUS_W / 2 + RAND
B_Y0, B_Y1 = -AUS_H / 2 - RAND_UNTEN, AUS_H / 2 + RAND
L_X0 = X_LINKS - LEISTE_B
VERSATZ = max(0.0, HOLZ - PCB_Z0)        # Holz dicker als 7,6 mm: Glas sitzt um so viel zurück (kein Fräsen nötig)
PCB_Z0 += VERSATZ
PCB_Z1 += VERSATZ
TR_FRONT = HOLZ                           # Vorderseite Träger = Holzrückseite


def rrect(w, h, r=1.0):
    r = min(r, min(w, h) / 2 - 0.01)
    return CrossSection.square([w - 2 * r, h - 2 * r], center=True).offset(r, JoinType.Round, circular_segments=SEG)


def platte(cs, z0, z1):
    return cs.extrude(z1 - z0).translate([0, 0, z0])


def cyl(d, z0, z1, x=0.0, y=0.0):
    return Manifold.cylinder(z1 - z0, d / 2, d / 2, SEG).translate([x, y, z0])


def quader(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def bauteile(bed):
    for x0, y0, z0, x1, y1, z1, _ in BAUTEILE:
        q = (x0, y0, z0 + STEP_Z + VERSATZ, x1, y1, z1 + STEP_Z + VERSATZ)
        if (q[3] - q[0]) < 200 and bed(q):
            yield q


# ---------------------------------------------------------------------------------------------------
def traeger():
    aussen = rrect(PCB_W + 2 * TR_RAND, PCB_H + 2 * TR_RAND, 3.0)
    pcb = rrect(PCB_W + 2 * LUFT_PCB, PCB_H + 2 * LUFT_PCB, 0.5)
    innen = rrect(PCB_W - 2 * AUFLAGE, PCB_H - 2 * AUFLAGE, 1.0)
    hinten = PCB_Z1 + TR_T
    teil = platte(aussen - pcb, TR_FRONT, PCB_Z1) + platte(aussen - innen, PCB_Z1, hinten)
    for x, y in LOECHER:                                     # Stifte durch die Platine
        teil += cyl(STIFT_D, PCB_Z0 + 0.2, PCB_Z1, x, y)
    # Aussparungen für Bauteile hinter der Platine bzw. am Rand
    for x0, y0, z0, x1, y1, z1 in bauteile(lambda q: q[5] > PCB_Z0):
        k = KOLLISION_LUFT
        el, er, eu, eo = next((e for xm, ym, e in KOLLISION_EXTRA if x0 < xm < x1 and y0 < ym < y1), (0, 0, 0, 0))
        y_u = max(y0 - k - eu, -PCB_H / 2 - LUFT_PCB)        # höchstens bis zur Platinenkante
        y_o = min(y1 + k + eo, PCB_H / 2 + LUFT_PCB)
        teil -= quader(x0 - k - el, y_u, max(z0, TR_FRONT) - k, x1 + k + er, y_o, hinten + 1)
    for x, y in LOECHER:                                     # Ring um die Stifte bleibt immer stehen
        sy = 1 if y > 0 else -1
        y_a, y_i = sy * (PCB_H / 2 + LUFT_PCB), sy * (PCB_H / 2 - AUFLAGE - 1.5)
        teil += quader(x - 3.0, min(y_a, y_i), PCB_Z1, x + 3.0, max(y_a, y_i), hinten)
        teil += cyl(STIFT_D, PCB_Z0 + 0.2, PCB_Z1, x, y)
    for x, y in schrauben_traeger():
        teil -= cyl(HOLZSCHRAUBE_D, TR_FRONT - 0.1, hinten + 0.1, x, y)
        teil -= Manifold.cylinder(1.8, HOLZSCHRAUBE_D / 2, 3.6, SEG).translate([x, y, hinten - 1.8])
    return teil


def schrauben_traeger():
    xa, ya = PCB_W / 2 + TR_RAND / 2, PCB_H / 2 + TR_RAND / 2
    return [(x, y) for x in (-90.0, 0.0, 90.0) for y in (ya, -ya)] + [(xa, 0.0), (-xa, 0.0)]


def stahl_nuten():
    b = STAHL_B + 0.4
    y_o = AUS_H / 2 + (RAND - b) / 2         # unten gleich weit vom Ausschnitt; darunter bleibt Platz für den Sensor
    m = Manifold()
    for y0 in (y_o, -y_o - b):
        m += quader(X_LINKS + 1.0, y0, -STAHL_DECKEL - STAHL_T - 0.1, B_X1 - R_ECKE, y0 + b, -STAHL_DECKEL)
    return m, [y_o + b / 2, -(y_o + b / 2)]


def passstifte():
    return [(B_X1 - RAND / 2, AUS_H / 2 - 20), (B_X1 - RAND / 2, -AUS_H / 2 + 20)]


def kanten_profil(r, n=16):
    """(dz, Versatz) von der Vorderseite aus: Rundung, am Druckbett als 45°-Fase (druckbar ohne Stütze)."""
    t = r * (1 - 2 ** -0.5)
    out = []
    for i in range(n):
        dz = (i + 0.5) / n * r
        v = r - (r * r - (r - dz) ** 2) ** 0.5 if dz >= t else t + (t - dz)
        out.append((i / n * r, (i + 1) / n * r, v))
    return out


def huelle():
    """Gemeinsame Außenform von Blende + Schriftleiste: runde Ecken, gerundete Vorderkante."""
    w, h = B_X1 - L_X0, B_Y1 - B_Y0
    grund = rrect(w, h, R_ECKE).translate([(L_X0 + B_X1) / 2, (B_Y0 + B_Y1) / 2])
    z0 = -BLENDE_T
    m = platte(grund, z0 + R_KANTE, 1)
    for a, b, v in kanten_profil(R_KANTE):
        m += platte(grund.offset(-v, JoinType.Round, circular_segments=SEG), z0 + a, z0 + b)
    return m


def fenster_schnitt():
    f = rrect(FENSTER_W, FENSTER_H, 1.0).translate([FENSTER_DX, FENSTER_DY])
    z0 = -BLENDE_T
    m = platte(f, z0 + R_FENSTER - 0.01, 1)
    for a, b, v in kanten_profil(R_FENSTER):
        m += platte(f.offset(v, JoinType.Round, circular_segments=SEG), z0 - 1 if a == 0 else z0 + a, z0 + b)
    return m


def steckpins():
    """Pins auf der Überlappung der Leiste (z = -BLENDE_T/2), Löcher in der Zunge der Blende."""
    x = X_LINKS - UEBERLAPP / 2
    return [(x, y) for y in (B_Y1 - 20.0, (B_Y0 + B_Y1) / 2, B_Y0 + 20.0)]


def schattenfuge():
    """V-Nut vorne an der Stoßfuge: 45°-Fase an beiden Kanten, versteckt die Toleranz."""
    x0, x1, z = X_LINKS - FUGE, X_LINKS, -BLENDE_T
    v = CrossSection([np.array([(x0 - FUGE_FASE, z - 0.01), (x1 + FUGE_FASE, z - 0.01),
                                (x1, z + FUGE_FASE), (x0, z + FUGE_FASE)])])
    lang = B_Y1 - B_Y0 + 2
    return v.extrude(lang).rotate([90, 0, 0]).translate([0, B_Y1 + 1, 0])


def front_teilen(m, d=FRONT_SCHICHT):
    """(Frontschicht, Rest): Frontschicht = die ersten d mm ab der Sichtseite (z = -BLENDE_T)."""
    schicht = quader(-500, -500, -BLENDE_T - 1, 500, 500, -BLENDE_T + d)
    return m ^ schicht, m - schicht


def huelle_kern(m, x0, x1, fenster=False, d=FRONT_SCHICHT, w=WAND):
    """(getönte Hülle, schwarzer Kern): Hülle = Frontschicht + Wand w an allen sichtbaren Kanten.
    Der Kern liegt innen zwischen x0 und x1 (Stoßfuge freihalten) und reicht hinten bis zur Holzseite."""
    grund = rrect(B_X1 - L_X0, B_Y1 - B_Y0, R_ECKE).translate([(L_X0 + B_X1) / 2, (B_Y0 + B_Y1) / 2])
    innen = (grund.offset(-w, JoinType.Round, circular_segments=SEG)
             ^ CrossSection.square([x1 - x0, 1000]).translate([x0, -500]))
    if fenster:
        f = rrect(FENSTER_W, FENSTER_H, 1.0).translate([FENSTER_DX, FENSTER_DY])
        innen -= f.offset(R_FENSTER + w, JoinType.Round, circular_segments=SEG)
    kern = m ^ platte(innen, -BLENDE_T + d, 1)
    return m - kern, kern


def hinten_teilen(m, d=STREU_SCHICHT):
    """(Rest, Hinterschicht): Hinterschicht = die letzten d mm zur Rückseite (z = 0)."""
    schicht = quader(-500, -500, -d, 500, 500, 1)
    return m - schicht, m ^ schicht


def testkachel(dicken=(0.4, 0.6, 0.8, 1.2), feld=20.0, t=BLENDE_T):
    """Felder nebeneinander, je andere Frontschicht; Kern wie ein Schriftbalken. Rückseite: Punkte = Feldnummer."""
    front, rahmen, kern = Manifold(), Manifold(), Manifold()
    for i, d in enumerate(dicken):
        x0 = i * feld
        f = quader(x0, 0, 0, x0 + feld, feld, d)
        k = quader(x0 + 7, 3, d, x0 + feld - 7, feld - 3, t)
        r = quader(x0, 0, d, x0 + feld, feld, t) - k
        for j in range(i + 1):
            r -= cyl(1.5, t - 0.6, t + 1, x0 + 3 + j * 3, 2.0)
        front, rahmen, kern = front + f, rahmen + r, kern + k
    streuer = kern ^ quader(-1, -1, t - STREU_SCHICHT, len(dicken) * feld + 1, feld + 1, t + 1)
    return front, rahmen, kern - streuer, streuer


def blende():
    # Blende liegt vor dem Holz: z von -BLENDE_T .. 0 (Holzvorderseite = Glasvorderseite)
    teil = quader(X_LINKS, B_Y0, -BLENDE_T, B_X1, B_Y1, 0) \
        + quader(B_X0 + FUGE, B_Y0, -BLENDE_T / 2 + FUGE, X_LINKS + 0.01, B_Y1, 0)
    teil = (teil ^ huelle()) - fenster_schnitt() - schattenfuge()
    nuten, _ = stahl_nuten()
    teil -= nuten
    for x, y in passstifte():
        teil += cyl(PASSSTIFT_D, 0, PASSSTIFT_L, x, y)
    for x, y in steckpins():
        teil -= cyl(STECK_D + 2 * STECK_LUFT, -BLENDE_T / 2 - 0.1, -BLENDE_T / 2 + STECK_H + 0.2, x, y)
    return teil


SCHRIFT_ECKE = 0.4                        # Radius für Innenecken der Schrift


def text_poly(s, hoehe):
    tp = TextPath((0, 0), s, size=10, prop=FONT)
    polys = sorted((Polygon(p) for p in tp.to_polygons() if len(p) > 2), key=lambda p: -p.area)
    g = Polygon()
    for p in polys:
        g = g.difference(p) if g.contains(p) else g.union(p)
    b = g.bounds
    f = hoehe / (b[3] - b[1])
    g = scale(g, f, f, origin=(0, 0))
    # spitze Innenecken (z. B. im Loch des „D“) leicht runden, sonst bleibt im Slicer ein Spalt in der Ecke
    g = g.buffer(SCHRIFT_ECKE, quad_segs=8).buffer(-SCHRIFT_ECKE, quad_segs=8)
    b = g.bounds
    return translate(g, -(b[0] + b[2]) / 2, -b[1])


def aus_shapely(g, z0, z1):
    m = Manifold()
    for p in (list(g.geoms) if hasattr(g, "geoms") else [g]):
        p = orient(p, 1.0)
        cs = CrossSection([np.array(p.exterior.coords[:-1])] + [np.array(i.coords[:-1]) for i in p.interiors])
        m += platte(cs, z0, z1)
    return m


def leiste():
    xm = L_X0 + LEISTE_B / 2                 # Schrift mittig in der sichtbaren Leiste
    ym = (B_Y0 + B_Y1) / 2
    zeichen, abstand = ["1", "7", "0", "1", "", "D"], ZIFFER_H + 3.0
    gesamt = (len(zeichen) - 1) * abstand + ZIFFER_H
    y, teile = ym + gesamt / 2 - ZIFFER_H, []
    for z in zeichen:
        if z:
            teile.append(translate(text_poly(z, ZIFFER_H), xm, y))
        y -= abstand
    oben, unten = ym + gesamt / 2 + 6, ym - gesamt / 2 - 6
    teile.append(Point(xm, oben).buffer(R_KAPPE, resolution=64).intersection(box(xm - 20, oben, xm + 20, oben + 20)))
    teile.append(Point(xm, unten).buffer(R_KAPPE, resolution=64).intersection(box(xm - 20, unten - 20, xm + 20, unten)))
    deko = unary_union(teile)
    rahmen = quader(L_X0, B_Y0, -BLENDE_T, X_LINKS - FUGE, B_Y1, -BLENDE_T / 2) \
        + quader(L_X0, B_Y0, -BLENDE_T / 2, X_LINKS - UEBERLAPP - FUGE, B_Y1, 0)
    schrift = aus_shapely(deko, -BLENDE_T + SCHRIFT_VORNE, 0)
    rahmen -= schrift
    rahmen ^= huelle()
    rahmen -= schattenfuge()
    schrift ^= huelle()
    for x, y in steckpins():
        rahmen += cyl(STECK_D, -BLENDE_T / 2 - 0.01, -BLENDE_T / 2 + STECK_H, x, y)
    b = STAHL_B + 0.4
    stuecke = [(oben + R_KAPPE + 3, B_Y1 - 2), (B_Y0 + 2, unten - R_KAPPE - 3)]
    for y0, y1 in stuecke:
        if y1 - y0 > 8:
            rahmen -= quader(xm - b / 2, y0, -STAHL_DECKEL - STAHL_T - 0.1, xm + b / 2, y1, -STAHL_DECKEL)
    return rahmen, schrift, deko, xm, stuecke


def magnete(xm, stuecke):
    _, ys = stahl_nuten()
    return [(x, y) for y in ys for x in (-80.0, -30.0, 30.0, 80.0)] + [(xm, (a + b) / 2) for a, b in stuecke if b - a > 8]


def holz_bauteile():
    """Bauteile, die vor die Platine ins Holz ragen (hinten Tasche ins Holz)."""
    return list(bauteile(lambda q: q[2] < PCB_Z0 and (abs(q[0]) > GLAS_W / 2 or abs(q[3]) > GLAS_W / 2
                                                     or q[1] < -GLAS_H / 2 or q[4] > GLAS_H / 2)))


# ---- Anriss- und Bohrlehre (2 Hälften, Schwalbenschwanz) ---------------------------------------------
LEHRE_T, LEHRE_RAND = 4.0, 10.0
LEHRE_TEIL_X = -20.0                      # Trennfuge (zwischen Magnet x=-30 und Schraube x=0)
SCHWALBE = (8.0, 14.0, 8.0)               # Hals, Kopf, Tiefe
SCHWALBE_LUFT = 0.15


def lehre(deko, xm, stuecke):
    """Durchgehende Löcher markieren dieselbe Holzstelle von vorne und (umgedreht) von hinten."""
    x0, x1 = L_X0 - LEHRE_RAND, max(B_X1, PCB_W / 2 + TR_RAND) + LEHRE_RAND
    y1 = max(B_Y1, PCB_H / 2 + TR_RAND) + LEHRE_RAND
    y0 = min(B_Y0, -PCB_H / 2 - TR_RAND) - LEHRE_RAND
    platte_2d = box(x0, y0, x1, y1)
    loecher = [box(-AUS_W / 2, -AUS_H / 2, AUS_W / 2, AUS_H / 2)]                  # Ausschnitt: Innenkante = Anriss
    loecher += [Point(x, y).buffer(1.05, 32) for x, y in schrauben_traeger()]      # 2-mm-Bohrer (von hinten)
    loecher += [Point(x, y).buffer(MAGNET_D / 2 + 0.1, 48) for x, y in magnete(xm, stuecke)]
    loecher += [Point(x, y).buffer(PASSSTIFT_D / 2 + 0.15, 32) for x, y in passstifte()]
    # Taschen hinten; der vermutete USB-C-Stecker unten mittig (ragt bis vorne durchs Holz) bleibt draußen, bis klar ist,
    # ob dort ein Kabel hinkommt
    loecher += [box(a - 0.5, b - 0.5, c + 0.5, d + 0.5) for a, b, z0, c, d, _ in holz_bauteile() if z0 > 0.5]
    b = deko.bounds
    loecher.append(box(b[0] - 1, b[1] - 1, b[2] + 1, b[3] + 1))                    # Lichtschlitz Schriftleiste
    # Mittenkerben aussen zum Ausrichten an angezeichneten Mittellinien
    loecher += [box(-1, y1 - 3, 1, y1 + 1), box(-1, y0 - 1, 1, y0 + 3), box(x0 - 1, -1, x0 + 3, 1), box(x1 - 3, -1, x1 + 1, 1)]
    ring = platte_2d.difference(unary_union(loecher))

    hals, kopf, tiefe = SCHWALBE
    def schwalbe(yc, luft):
        return Polygon([(LEHRE_TEIL_X - 0.01, yc - hals / 2 - luft), (LEHRE_TEIL_X + tiefe + luft, yc - kopf / 2 - luft),
                        (LEHRE_TEIL_X + tiefe + luft, yc + kopf / 2 + luft), (LEHRE_TEIL_X - 0.01, yc + hals / 2 + luft)])
    ym_o, ym_u = (AUS_H / 2 + y1) / 2, (-AUS_H / 2 + y0) / 2
    links = ring.intersection(box(x0 - 1, y0 - 1, LEHRE_TEIL_X, y1 + 1))
    rechts = ring.intersection(box(LEHRE_TEIL_X, y0 - 1, x1 + 1, y1 + 1))
    for yc in (ym_o, ym_u):
        links = links.union(schwalbe(yc, 0).intersection(ring))
        rechts = rechts.difference(schwalbe(yc, SCHWALBE_LUFT))
    beschriftung = aus_shapely(translate(text_poly("VORNE  oben", 6), (x0 + x1) / 2 + 40, y1 - 9), LEHRE_T - 0.6, LEHRE_T + 1)
    return [aus_shapely(t, 0, LEHRE_T) - beschriftung for t in (links, rechts)]


# ---- Schablone fürs Holz (Ansicht von vorne, 1:1) ----------------------------------------------------
def holz_schablone(deko, xm, stuecke):
    x_min, x_max = L_X0 - 20, max(B_X1, PCB_W / 2 + TR_RAND) + 20
    y_min, y_max = min(B_Y0, -PCB_H / 2 - TR_RAND) - 30, max(B_Y1, PCB_H / 2 + TR_RAND) + 20
    w, h = x_max - x_min, y_max - y_min
    px = lambda x: x - x_min  # noqa: E731
    py = lambda y: y_max - y  # noqa: E731

    def rect(x0, y0, x1, y1, farbe, extra=""):
        return (f'<rect x="{px(x0):.2f}" y="{py(y1):.2f}" width="{x1 - x0:.2f}" height="{y1 - y0:.2f}" '
                f'fill="none" stroke="{farbe}" stroke-width="0.3" {extra}/>')

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.1f}mm" height="{h:.1f}mm" viewBox="0 0 {w:.1f} {h:.1f}">',
         rect(-AUS_W / 2, -AUS_H / 2, AUS_W / 2, AUS_H / 2, "black"),
         rect(L_X0, B_Y0, B_X1, B_Y1, "#999", 'stroke-dasharray="2 2"')]
    for x, y in schrauben_traeger():
        s.append(f'<circle cx="{px(x):.2f}" cy="{py(y):.2f}" r="1" fill="none" stroke="red" stroke-width="0.3"/>')
    for x, y in magnete(xm, stuecke):
        s.append(f'<circle cx="{px(x):.2f}" cy="{py(y):.2f}" r="{MAGNET_D / 2:.2f}" fill="none" stroke="blue" stroke-width="0.3"/>')
    for x, y in passstifte():
        s.append(f'<circle cx="{px(x):.2f}" cy="{py(y):.2f}" r="{PASSSTIFT_D / 2 + 0.1:.2f}" fill="none" stroke="purple" stroke-width="0.3"/>')
    for x0, y0, z0, x1, y1, z1 in holz_bauteile():
        s.append(rect(x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5, "orange"))
    b = deko.bounds
    s.append(rect(b[0] - 1, b[1] - 1, b[2] + 1, b[3] + 1, "#c0c"))
    legende = [f"Ansicht von VORNE, 1:1 drucken. Holz angenommen {HOLZ} mm.",
               f"Schwarz: Ausschnitt {AUS_W:.1f} x {AUS_H:.1f} mm. Grau gestrichelt: Blende + Schriftleiste.",
               "Rot: Träger-Schrauben (von hinten, vorbohren 2 mm). Violett: Passstift-Bohrungen Ø3,2 x 3,5 tief.",
               f"Blau: Magnete Ø{MAGNET_D:.0f} x {MAGNET_H:.0f} mm. Pink: Lichtschlitz hinter der Schrift.",
               "Orange: Bauteile ragen vor die Platine ins Holz -> hinten kleine Tasche fräsen.",
               f"Glas sitzt {VERSATZ:.1f} mm hinter der Holzoberfläche (Holz {HOLZ} mm, Platine 7,6 mm hinter dem Glas)."]
    for i, t in enumerate(legende):
        s.append(f'<text x="3" y="{h - 26 + i * 4.2:.1f}" font-size="3.2" font-family="sans-serif">{t}</text>')
    s.append("</svg>")
    (OUT / "holz_schablone.svg").write_text("\n".join(s))


def speichern(m, name, umdrehen=False, off=None, spiegeln=True, schreiben=True, einzelteil=False):
    """einzelteil=True: nur Baustein für eine 3MF-Datei, landet in stl/einzelteile/."""
    me = m.to_mesh()
    t = trimesh.Trimesh(vertices=me.vert_properties[:, :3], faces=me.tri_verts, process=False)
    if spiegeln:                          # Vorderansicht -> echte Lage (siehe BAUTEILE)
        t.vertices[:, 0] *= -1
        t.faces = t.faces[:, ::-1]
    if umdrehen:
        t.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    off = -t.bounds[0] if off is None else off
    t.apply_translation(off)
    if not schreiben:
        return off
    ziel = OUT / "einzelteile" if einzelteil else OUT
    ziel.mkdir(parents=True, exist_ok=True)
    t.export(ziel / f"{name}.stl")
    print(f"{name:20s} {t.extents.round(1)}  wasserdicht={t.is_watertight}")
    return off


if __name__ == "__main__":
    speichern(traeger(), "1_traeger", umdrehen=True)        # Flansch-Vorderseite aufs Bett? -> Rückseite oben
    b = blende()
    off = speichern(b, "2_blende")
    for teil, name in zip(huelle_kern(b, X_LINKS + WAND, 500, fenster=True), ("huelle", "kern")):
        speichern(teil, f"2_blende_{name}", off=off, einzelteil=True)
    lr, ls, deko, xm, st = leiste()
    off = speichern(lr + ls, "", schreiben=False)
    speichern(lr, "3_leiste_rahmen", off=off, einzelteil=True)
    speichern(ls, "3_leiste_schrift", off=off, einzelteil=True)
    (lr_h, lr_k), (ls_f, ls_k) = huelle_kern(lr, -500, X_LINKS - FUGE - WAND), front_teilen(ls)
    speichern(lr_h + ls_f, "3_leiste_huelle", off=off, einzelteil=True)
    speichern(lr_k, "3_leiste_rahmen_kern", off=off, einzelteil=True)
    ls_kern, ls_streu = hinten_teilen(ls_k)
    speichern(ls_kern, "3_leiste_schrift_kern", off=off, einzelteil=True)
    speichern(ls_streu, "3_leiste_streuer", off=off, einzelteil=True)
    for teil, name in zip(testkachel(), ("front", "rahmen", "kern", "streuer")):
        speichern(teil, f"5_testkachel_{name}", off=np.zeros(3), spiegeln=False, einzelteil=True)
    holz_schablone(deko, xm, st)
    for i, t in enumerate(lehre(deko, xm, st)):
        # Lehre liegt mit z nach vorne (zum Betrachter): Vorderansicht = Ansicht von oben, nicht spiegeln
        speichern(t, f"4_lehre_{'links' if i == 0 else 'rechts'}", spiegeln=False)
    print(f"Holzausschnitt {AUS_W:.1f} x {AUS_H:.1f} mm, Träger {PCB_W + 2 * TR_RAND:.1f} x {PCB_H + 2 * TR_RAND:.1f} mm, "
          f"Blende {B_X1 - B_X0:.1f} x {B_Y1 - B_Y0:.1f} mm")
