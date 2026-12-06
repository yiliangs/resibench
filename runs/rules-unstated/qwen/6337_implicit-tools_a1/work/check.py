import json, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]
U = np.array([0.823, -0.568]); V = np.array([0.568, 0.823])
def st(p):
    p = np.array(p); return (round(float(p@U), 2), round(float(p@V), 2))

L = json.load(open(sys.argv[1] if len(sys.argv) > 1 else '/home/agent/work/walls_only.json'))
fac = L['facade']
bands = [OUT.difference(OUT.buffer(-fac))]
for w in L['walls']:
    if w['thickness'] > 0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
obs = unary_union(bands + CORES)
free = OUT.difference(obs)
zero = [LineString(w['path']) for w in L['walls'] if w['thickness'] == 0]
if zero:
    from shapely.ops import polygonize
    faces = list(polygonize(unary_union([free.boundary] + zero)))
else:
    faces = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
faces = [f for f in faces if f.area > 0.02]
faces.sort(key=lambda f: -f.area)
print("n faces", len(faces), "free area", round(free.area, 2))
for i, f in enumerate(faces):
    c = f.representative_point()
    pts = np.array([st(q) for q in f.exterior.coords])
    lo = pts.min(axis=0).round(1); hi = pts.max(axis=0).round(1)
    print(i, round(f.area, 2), "st=", st([c.x, c.y]), "xy=", [round(c.x, 2), round(c.y, 2)], "s[%.1f,%.1f] t[%.1f,%.1f]" % (lo[0], hi[0], lo[1], hi[1]))
if len(sys.argv) > 2:
    json.dump([{"i": i, "area": f.area, "xy": [f.representative_point().x, f.representative_point().y]} for i, f in enumerate(faces)], open(sys.argv[2], 'w'))
