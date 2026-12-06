import json
from layout_build import OUT, CORES, band
from shapely.geometry import Point
from shapely.ops import unary_union, polygonize

layout=json.load(open('layout.json'))
facade=layout['facade']
usable=OUT.buffer(-facade,join_style=2,cap_style=3)
bands=[band(w['path'],w['thickness']) for w in layout['walls']]
lines=[usable.boundary]+[c.boundary for c in CORES]+[b.boundary for b in bands]
faces=list(polygonize(unary_union(lines)))
rows=[]
for f in faces:
    if f.area<1e-6: continue
    rp=f.representative_point()
    if not usable.contains(rp): continue
    if any(c.contains(rp) for c in CORES): continue
    if any(b.contains(rp) for b in bands): continue
    labs=[L for L in layout['labels'] if f.contains(Point(L['at']))]
    c=f.centroid
    rows.append((round(f.area,2),round(c.x,2),round(c.y,2),[(L['type'],L.get('unit')) for L in labs]))
for r in sorted(rows,key=lambda r:(r[2],r[1])):
    print(r)
print("total faces",len(rows))
