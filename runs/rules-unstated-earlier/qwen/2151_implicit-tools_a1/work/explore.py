import json, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area)

# find dominant edge direction
coords = data['outline']
edges = []
for i in range(len(coords)):
    a = np.array(coords[i]); b = np.array(coords[(i+1)%len(coords)])
    d = b-a; L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 180
    edges.append((L, ang, a, b))
for L, ang, a, b in sorted(edges, reverse=True)[:12]:
    print(f'len {L:.2f} ang {ang:.2f} {a} -> {b}')
