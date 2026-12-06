import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import numpy as np

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area)

# find dominant edge angle
pts = data['outline']
edges = []
for i in range(len(pts)):
    a = np.array(pts[i]); b = np.array(pts[(i+1) % len(pts)])
    d = b - a; L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 90
    edges.append((L, ang, a, b))
edges.sort(key=lambda e: -e[0])
for L, ang, a, b in edges[:8]:
    print(round(L,2), round(ang,3), a, b)
