import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import numpy as np

DATA = json.loads(open('/home/agent/work/input.json').read())
outline = Polygon(DATA['outline'])
print('area', outline.area, DATA['plate_area'])

# edge directions weighted by length, mod 90
edges = []
pts = DATA['outline']
for i in range(len(pts)):
    a = np.array(pts[i]); b = np.array(pts[(i+1) % len(pts)])
    d = b - a
    L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 90
    edges.append((L, ang, a, b))
tot = sum(e[0] for e in edges)
print('perimeter', tot)
# cluster
for L, ang, a, b in sorted(edges, key=lambda e: -e[0])[:14]:
    print(round(L,2), round(ang,2), a, b)

# weighted main direction: use long edges
import collections
bins = collections.defaultdict(float)
for L, ang, a, b in edges:
    bins[round(ang,1)] += L
for k in sorted(bins, key=lambda k:-bins[k])[:10]:
    print('bin', k, round(bins[k],2), round(100*bins[k]/tot,1))
