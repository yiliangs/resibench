import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import make_valid

inp = json.load(open('input.json'))
outline = Polygon(inp['outline'])
print('outline valid', outline.is_valid, 'area', outline.area)

# find main direction: longest edges
pts = inp['outline']
edges = []
for i in range(len(pts)):
    a = np.array(pts[i]); b = np.array(pts[(i+1)%len(pts)])
    d = b-a; L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 180
    edges.append((L, ang, a, b))
edges.sort(reverse=True, key=lambda e: e[0])
for L, ang, a, b in edges[:12]:
    print(f'len {L:.2f} ang {ang:.2f} {a} -> {b}')

# weighted main direction modulo 90
from collections import defaultdict
w = defaultdict(float)
for L, ang, a, b in edges:
    key = round(ang % 90, 1)
    w[key] += L
top = sorted(w.items(), key=lambda kv: -kv[1])[:10]
print('angle histogram mod 90:', top)
