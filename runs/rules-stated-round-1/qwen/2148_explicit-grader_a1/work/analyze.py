import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

DATA = json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
TH = math.radians(50.0)
C, S = math.cos(TH), math.sin(TH)

def rot(p):
    x, y = p
    return (x*C - y*S, x*S + y*C)

def unrot(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

outline = Polygon([rot(p) for p in DATA['outline']])
print('outline bounds (design frame):', [round(v,3) for v in outline.bounds])
print('outline area:', round(outline.area,2))
cores = []
for c in DATA['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        g = Polygon([rot(p) for p in poly['exterior']], [[rot(p) for p in h] for h in poly.get('holes',[])])
    else:
        g = Polygon([rot(p) for p in poly])
    cores.append((c['type'], g))
    print(c['type'], [round(v,3) for v in g.bounds], 'area', round(g.area,2))

# long edge directions of outline
from collections import defaultdict
dirs = defaultdict(float)
pts = DATA['outline']
tot = 0
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1)%len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1]); tot += L
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    dirs[round(ang)] += L
print('outline total length', round(tot,1))
for k in sorted(dirs, key=lambda k:-dirs[k])[:8]:
    print('dir mod90', k, 'len', round(dirs[k],1), 'share', round(dirs[k]/tot,3))
