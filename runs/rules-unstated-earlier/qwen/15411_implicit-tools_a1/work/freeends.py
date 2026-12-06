import json
from layout_build import OUT, CORES, band
from shapely.geometry import Point, LineString

layout=json.load(open('layout.json'))
facade=layout['facade']
usable=OUT.buffer(-facade,join_style=2,cap_style=3)
fband=OUT.difference(usable)
bands=[band(w['path'],w['thickness']) for w in layout['walls']]
coreunion=CORES[0].union(CORES[1])
for i,w in enumerate(layout['walls']):
    p=w['path']; t=w['thickness']
    for end in (p[0],p[-1]):
        pt=Point(end)
        # covered by facade band, core, or another wall band (with small tolerance)?
        ok = fband.buffer(0.02).contains(pt) or coreunion.buffer(0.02).contains(pt)
        if not ok:
            for j,b in enumerate(bands):
                if j==i: continue
                if b.buffer(0.02).contains(pt):
                    ok=True; break
        if not ok:
            print(f"wall {i} t={t} free end {end}  path={p}")
