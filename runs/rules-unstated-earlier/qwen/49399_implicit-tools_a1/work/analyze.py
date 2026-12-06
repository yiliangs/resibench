import json, numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])
print('area', out.area, D['plate_area'])
pts = np.array(D['outline'])
# edge lengths and directions
n = len(pts)
edges = []
for i in range(n):
    a, b = pts[i], pts[(i+1) % n]
    v = b - a
    L = np.hypot(*v)
    ang = np.degrees(np.arctan2(v[1], v[0])) % 180
    edges.append((L, ang, a.tolist(), b.tolist()))
edges.sort(key=lambda e: -e[0])
for e in edges[:12]:
    print(round(e[0],2), round(e[1],2), e[2], e[3])
