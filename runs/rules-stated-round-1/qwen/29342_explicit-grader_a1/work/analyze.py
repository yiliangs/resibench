import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import numpy as np

inp = json.load(open('/home/agent/work/input.json'))
out = Polygon(inp['outline'])
print('area', out.area)

# main directions: cluster edge directions mod 90
edges = []
c = list(out.exterior.coords)
for a, b in zip(c[:-1], c[1:]):
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 90
    edges.append((L, ang, a, b))
tot = sum(e[0] for e in edges)
print('perimeter', tot)
for L, ang, a, b in sorted(edges, reverse=True)[:12]:
    print(round(L,2), round(ang,2), a, b)
