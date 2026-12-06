import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'bounds', outline.bounds)
coords = data['outline']
n = len(coords)
edges = []
tot = 0
for i in range(n):
    a = np.array(coords[i]); b = np.array(coords[(i+1) % n])
    L = np.linalg.norm(b-a)
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
    edges.append((L, ang, tuple(a), tuple(b)))
    tot += L
print('perimeter', tot)
# histogram of directions modulo 90
from collections import defaultdict
buckets = defaultdict(float)
for L, ang, a, b in edges:
    buckets[round(ang % 90, 1)] += L
for k in sorted(buckets, key=lambda k: -buckets[k])[:15]:
    print('dir mod90', k, round(buckets[k],2), round(100*buckets[k]/tot,1))
print()
for L, ang, a, b in sorted(edges, key=lambda e: -e[0])[:25]:
    print(round(L,2), round(ang,2), a, b)
print()
for c in data['cores']:
    p = Polygon(c['polygon'])
    print(c['type'], 'area', round(p.area,2), 'centroid', [round(v,2) for v in p.centroid.coords[0]], 'bounds', [round(v,2) for v in p.bounds])
