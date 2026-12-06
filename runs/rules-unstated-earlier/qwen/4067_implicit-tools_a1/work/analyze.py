import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import numpy as np

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
print('area', out.area, data['plate_area'])
print('bounds', out.bounds)

# long axis direction estimate from long edges
verts = data['outline']
edges = []
n = len(verts)
for i in range(n):
    a = np.array(verts[i]); b = np.array(verts[(i+1)%n])
    L = np.linalg.norm(b-a)
    if L > 2:
        d = (b-a)/L
        if d[1] < 0: d = -d
        edges.append((L, d, a, b))
for L,d,a,b in edges:
    print(round(L,2), np.round(d,4), a, b)
