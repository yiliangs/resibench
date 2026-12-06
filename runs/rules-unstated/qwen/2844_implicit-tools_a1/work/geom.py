import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
outline = DATA['outline']

# dominant direction from long edges
import numpy as np
edges = []
n = len(outline)
for i in range(n):
    a = np.array(outline[i]); b = np.array(outline[(i+1)%n])
    d = b-a; L = np.linalg.norm(d)
    if L > 1.0:
        ang = math.atan2(d[1], d[0]) % (math.pi/2)
        edges.append((L, ang))
edges.sort(reverse=True)
for L, ang in edges[:12]:
    print(round(L,2), round(math.degrees(ang),2))
