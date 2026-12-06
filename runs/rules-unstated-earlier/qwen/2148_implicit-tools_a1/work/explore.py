import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'bounds', outline.bounds)

# find dominant directions from long edges
coords = data['outline']
n = len(coords)
edges = []
for i in range(n):
    a = np.array(coords[i]); b = np.array(coords[(i+1)%n])
    d = b-a; L = np.linalg.norm(d)
    if L > 2.0:
        ang = math.degrees(math.atan2(d[1], d[0])) % 180
        edges.append((L, ang, tuple(a), tuple(b)))
edges.sort(reverse=True)
for e in edges[:20]:
    print(f'len={e[0]:.2f} ang={e[1]:.2f} {e[2]} -> {e[3]}')

cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p.get('holes', []))
    else:
        poly = Polygon(p)
    cores.append((c['type'], poly))
    print(c['type'], round(poly.area,2), poly.centroid.coords[0])
print('total core area', sum(p.area for _,p in cores))
