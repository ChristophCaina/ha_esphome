"""Mehrfarbige 3MF-Dateien: je ein Objekt aus mehreren Teilen, Filament je Teil im Slicer wählbar.

- 2_blende_mehrfarbig.3mf: Hülle (getönt: Front + Außenkanten) + Kern (schwarz, innen)
- 3_leiste_mehrfarbig.3mf: Hülle (getönt: Front + Außenkanten) + Rahmen (Kern) + Schrift + Kappe oben + Kappe unten (ohne weiße Streuschicht)
- 3_leiste_einfach.3mf:    ohne Frontschicht (Rahmen, Schrift, Kappen durchgehend)
- 5_testkachel.3mf:        4 Felder mit 0,4 / 0,6 / 0,8 / 1,2 mm Frontschicht (Punkte hinten = Feld 1..4)
- 5_testkachel_rauchglas.3mf: dieselbe Kachel nur aus Rauchglas (Front + Fenster) und Schwarz (Rahmen)
"""
import zipfile
from pathlib import Path

import trimesh

STL = Path(__file__).resolve().parents[3] / "hardware/projects/enterprise/stl/display_halter"
# Filament-Vorbelegung: 1 = getönt (Front), 2 = Rahmen (schwarz), 3 = Schrift-Kern, 4/5 = Kappen
GETOENT, RAHMEN, SCHRIFT, KAPPE_O, KAPPE_U = 1, 2, 3, 4, 5


def lade(name):
    return trimesh.load(STL / "einzelteile" / f"{name}.stl")


def schrift_teilen(m):
    """Schrift-Mesh in Buchstaben, Kappe oben und Kappe unten aufteilen (Kappen = oberster/unterster Körper)."""
    k = sorted((b for b in m.split(only_watertight=False) if b.volume > 1), key=lambda b: b.centroid[1])
    return trimesh.util.concatenate(k[1:-1]), k[-1], k[0]


def mesh_xml(oid, name, m):
    v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return (f'<object id="{oid}" name="{name}" type="model"><mesh><vertices>{v}</vertices>'
            f'<triangles>{t}</triangles></mesh></object>')


def schreibe_3mf(datei, objektname, teile):
    objs = "".join(mesh_xml(i + 1, n, m) for i, (n, m, _) in enumerate(teile))
    comps = "".join(f'<component objectid="{i + 1}"/>' for i in range(len(teile)))
    gid = len(teile) + 1
    model = ('<?xml version="1.0" encoding="UTF-8"?>'
             '<model unit="millimeter" xml:lang="de" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{objs}<object id="{gid}" name="{objektname}" type="model"><components>{comps}</components>'
             f'</object></resources><build><item objectid="{gid}"/></build></model>')
    # Orca/Elegoo-Slicer: Teile benennen und Filament vorbelegen
    parts = "".join(f'<part id="{i + 1}" subtype="normal_part"><metadata key="name" value="{n}"/>'
                    f'<metadata key="extruder" value="{e}"/></part>' for i, (n, _, e) in enumerate(teile))
    cfg = (f'<?xml version="1.0" encoding="UTF-8"?><config><object id="{gid}">'
           f'<metadata key="name" value="{objektname}"/><metadata key="extruder" value="{teile[0][2]}"/>'
           f'{parts}</object></config>')
    types = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
             '<Default Extension="config" ContentType="text/xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(STL / datei, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", cfg)
    print(datei)
    for n, m, e in teile:
        print(f"  {n:12s} Filament {e}  {m.extents.round(1)}")


schreibe_3mf("2_blende_mehrfarbig.3mf", "Blende",
             [("Hülle", lade("2_blende_huelle"), GETOENT), ("Kern", lade("2_blende_kern"), RAHMEN)])

s, ko, ku = schrift_teilen(lade("3_leiste_schrift_kern"))
schreibe_3mf("3_leiste_mehrfarbig.3mf", "Schriftleiste 1701 D",
             [("Hülle", lade("3_leiste_huelle"), GETOENT), ("Rahmen", lade("3_leiste_rahmen_kern"), RAHMEN),
              ("Schrift", s, SCHRIFT), ("Kappe oben", ko, KAPPE_O), ("Kappe unten", ku, KAPPE_U)])

s, ko, ku = schrift_teilen(lade("3_leiste_schrift"))
schreibe_3mf("3_leiste_einfach.3mf", "Schriftleiste 1701 D (ohne Front)",
             [("Rahmen", lade("3_leiste_rahmen"), RAHMEN), ("Schrift", s, SCHRIFT),
              ("Kappe oben", ko, KAPPE_O), ("Kappe unten", ku, KAPPE_U)])

schreibe_3mf("5_testkachel.3mf", "Testkachel Frontschicht",
             [("Front", lade("5_testkachel_front"), GETOENT), ("Rahmen", lade("5_testkachel_rahmen"), RAHMEN),
              ("Kern", lade("5_testkachel_kern"), SCHRIFT),
              ("Streuer", lade("5_testkachel_streuer"), 4)])

schreibe_3mf("5_testkachel_rauchglas.3mf", "Testkachel nur Rauchglas + Schwarz",
             [("Rauchglas", trimesh.util.concatenate([lade("5_testkachel_front"), lade("5_testkachel_kern"),
                                                      lade("5_testkachel_streuer")]), GETOENT),
              ("Rahmen", lade("5_testkachel_rahmen"), RAHMEN)])
