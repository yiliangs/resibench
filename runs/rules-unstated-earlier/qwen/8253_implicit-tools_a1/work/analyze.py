import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import numpy as np

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
print('area', outline.area)

# principal direction from long edges
import collections
coords = inp['outline']
n = len(coords)
edges = []
for i in range(n):
    a = np.array(coords[i]); b = np.array(coords[(i+1)%n])
    d = b-a; L = np.linalg.norm(d)
    if L > 1.0:
        ang = math.degrees(math.atan2(d[1], d[0])) % 180
        edges.append((round(ang,1), round(L,2), coords[i], coords[(i+1)%n]))
for e in sorted(edges):
    print(e)
