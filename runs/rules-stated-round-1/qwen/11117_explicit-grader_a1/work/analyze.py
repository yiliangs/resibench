import json, math
from shapely.geometry import Polygon, LineString, MultiLineString
from shapely.ops import unary_union
import numpy as np

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'plate', data['plate_area'])

# edge directions weighted by length
edges = []
pts = data['outline']
for i in range(len(pts)):
    a = np.array(pts[i]); b = np.array(pts[(i+1)%len(pts)])
    d = b-a; L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 180
    edges.append((ang, L, a, b))
total = sum(e[1] for e in edges)
print('perimeter', total)
# cluster directions mod 90
from collections import defaultdict
# histogram mod 90
hist = defaultdict(float)
for ang, L, a, b in edges:
    hist[round(ang % 90)] += L
for k in sorted(hist):
    if hist[k] > total*0.02:
        print(k, round(hist[k],1))

# main long direction: find longest edges
edges_sorted = sorted(edges, key=lambda e:-e[1])
for ang,L,a,b in edges_sorted[:8]:
    print('edge ang %.2f len %.2f from %s to %s' % (ang, L, a, b))
