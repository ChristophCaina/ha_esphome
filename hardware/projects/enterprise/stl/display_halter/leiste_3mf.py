"""Schriftleiste als 3MF: ein Objekt, zwei Teile (Rahmen / Schrift), Filament je Teil im Slicer wählbar."""
import zipfile
import numpy as np
import trimesh
from pathlib import Path

STL = Path(__file__).parent / "stl"

OUT = STL / "3_leiste_mehrfarbig.3mf"
schrift = trimesh.load(STL / "3_leiste_schrift.stl").split(only_watertight=False)
schrift = sorted((k for k in schrift if k.volume > 1), key=lambda k: k.centroid[1])
kappe_unten, buchstaben, kappe_oben = schrift[0], schrift[1:-1], schrift[-1]
teile = [("Rahmen", trimesh.load(STL / "3_leiste_rahmen.stl"), 1),
         ("Schrift", trimesh.util.concatenate(buchstaben), 2),
         ("Kappe oben", kappe_oben, 3),
         ("Kappe unten", kappe_unten, 4)]


def mesh_xml(oid, name, m):
    v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return (f'<object id="{oid}" name="{name}" type="model"><mesh><vertices>{v}</vertices>'
            f'<triangles>{t}</triangles></mesh></object>')


objs = "".join(mesh_xml(i + 1, n, m) for i, (n, m, _) in enumerate(teile))
comps = "".join(f'<component objectid="{i + 1}"/>' for i in range(len(teile)))
gid = len(teile) + 1
model = ('<?xml version="1.0" encoding="UTF-8"?>'
         '<model unit="millimeter" xml:lang="de" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
         f'<resources>{objs}<object id="{gid}" name="Schriftleiste 1701 D" type="model"><components>{comps}</components></object>'
         f'</resources><build><item objectid="{gid}"/></build></model>')
# Orca/Elegoo-Slicer: Teile benennen und Extruder vorbelegen (1 = Rahmen, 2 = Schrift)
parts = "".join(f'<part id="{i + 1}" subtype="normal_part"><metadata key="name" value="{n}"/>'
                f'<metadata key="extruder" value="{e}"/></part>' for i, (n, _, e) in enumerate(teile))
cfg = (f'<?xml version="1.0" encoding="UTF-8"?><config><object id="{gid}">'
       f'<metadata key="name" value="Schriftleiste 1701 D"/><metadata key="extruder" value="1"/>{parts}</object></config>')
types = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
         '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
         '<Default Extension="config" ContentType="text/xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", types)
    z.writestr("_rels/.rels", rels)
    z.writestr("3D/3dmodel.model", model)
    z.writestr("Metadata/model_settings.config", cfg)

for n, m, e in teile:
    print(f"{n:12s} Filament {e}  {m.extents.round(1)}  Körper={len(m.split(only_watertight=False))}")
