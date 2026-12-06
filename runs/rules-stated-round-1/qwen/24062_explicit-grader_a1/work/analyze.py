import json, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
print('area', outline.area, 'plate', DATA['plate_area'])

# dominant direction modulo 90
edges = []
pts = DATA['outline']
for i in range(len(pts)):
    a = np.array(pts[i]); b = np.array(pts[(i+1) % len(pts)])
    d = b - a
    L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 90.0
    edges.append((L, ang, a, b))
total = sum(e[0] for e in edges)
print('perimeter', total)
# cluster
best = None
for L, ang, a, b in edges:
    w = sum(l for l, an, _, _ in edges if min(abs(an-ang), 90-abs(an-ang)) < 5)
    if best is None or w > best[0]:
        best = (w, ang)
print('dominant mod90 angle', best, 'frac', best[0]/total)
for L, ang, a, b in sorted(edges, reverse=True)[:12]:
    print(round(L,2), round(ang,2), a, b)

theta = math.radians(best[1])
R = np.array([[math.cos(theta), math.sin(theta)], [-math.sin(theta), math.cos(theta)]])
def tf(p):
    q = R @ np.array(p)
    return q
uv = [tf(p) for p in pts]
print('uv bbox', np.min(uv, axis=0), np.max(uv, axis=0))
for i, (p, q) in enumerate(zip(pts, uv)):
    print(i, p, [round(v,3) for v in q])
print('cores:')
for c in DATA['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = poly['exterior']
    else:
        ext = poly
    cp = Polygon(ext)
    print(c['type'], 'area', round(cp.area,3), 'uv', [[round(v,3) for v in tf(p)] for p in ext])
