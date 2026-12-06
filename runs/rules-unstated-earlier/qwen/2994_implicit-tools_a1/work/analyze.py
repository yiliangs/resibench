import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
print('area', out.area, 'plate', data['plate_area'])

# long axis direction from long edges
import collections
edges = []
c = list(out.exterior.coords)
for a,b in zip(c, c[1:]):
    v = np.array(b)-np.array(a)
    L = np.linalg.norm(v)
    if L > 1.0:
        ang = math.degrees(math.atan2(v[1], v[0])) % 180
        edges.append((round(L,2), round(ang,2), a, b))
for e in sorted(edges, reverse=True):
    print(e)
