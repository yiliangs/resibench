import json, math
import numpy as np
from shapely.geometry import Polygon

inp = json.load(open('/home/agent/work/prompt.md')) if False else None
# input embedded
data = json.loads(open('/home/agent/work/input.json').read())
outline = Polygon(data['outline'])
print('area', outline.area, 'plate', data['plate_area'])
pts = data['outline']
n = len(pts)
edges = []
for i in range(n):
    a = np.array(pts[i]); b = np.array(pts[(i+1) % n])
    d = b - a
    L = np.hypot(*d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 180
    edges.append((L, ang, a, b))
edges.sort(key=lambda e: -e[0])
tot = sum(e[0] for e in edges)
print('perimeter', tot)
for L, ang, a, b in edges[:14]:
    print(f'len {L:6.2f} ang {ang:7.2f}  {a} -> {b}')
# cluster angles mod 90
import collections
buckets = collections.defaultdict(float)
for L, ang, a, b in edges:
    buckets[round(ang % 90)] += L
for k in sorted(buckets):
    if buckets[k] > 3:
        print('angle mod90', k, 'len', round(buckets[k], 1))
