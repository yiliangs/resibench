import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])
print('area', out.area, 'perimeter', out.length, 'bounds', out.bounds)

# edge directions weighted by length, modulo 90
edges = []
pts = D['outline']
n = len(pts)
for i in range(n):
    a = np.array(pts[i]); b = np.array(pts[(i+1) % n])
    v = b - a; L = np.linalg.norm(v)
    ang = math.degrees(math.atan2(v[1], v[0])) % 90.0
    edges.append((L, ang, a, b))
tot = sum(e[0] for e in edges)
print('total edge len', tot)
# cluster angles mod 90 within 5 deg
for L, ang, a, b in sorted(edges, reverse=True)[:14]:
    print(f'len {L:6.2f} ang90 {ang:6.2f}  {a} -> {b}')

# find dominant direction: try each edge angle, sum lengths of edges within 5 deg mod 90
best = None
for L, ang, a, b in edges:
    s = sum(L2 for L2, ang2, _, _ in edges if min(abs(ang2-ang), 90-abs(ang2-ang)) <= 5)
    if best is None or s > best[0]:
        best = (s, ang)
print('dominant mod90 angle', best, 'share', best[0]/tot)
