import json, math
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
print('plate area', outline.area)

# main direction from long edges
import numpy as np
pts = DATA['outline']
edges = []
for i in range(len(pts)):
    a = pts[i]; b = pts[(i+1) % len(pts)]
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 180
    edges.append((L, ang))
edges.sort(reverse=True)
print('longest edges:', [(round(L,2), round(a,2)) for L,a in edges[:8]])
total = sum(L for L,_ in edges)
print('perimeter', total)

theta = math.radians(62.24)
d = (math.cos(theta), math.sin(theta))
p = (math.sin(theta), -math.cos(theta))
def uv(x, y):
    return (x*d[0]+y*d[1], x*p[0]+y*p[1])
def xy(u, v):
    return (u*d[0]+v*p[0], u*d[1]+v*p[1])

print('outline uv bounds:')
uvs = [uv(*q) for q in pts]
print('u', min(q[0] for q in uvs), max(q[0] for q in uvs))
print('v', min(q[1] for q in uvs), max(q[1] for q in uvs))

cores = []
for c in DATA['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        g = Polygon(poly['exterior'], poly.get('holes', []))
    else:
        g = Polygon(poly)
    cores.append((c['type'], g))
    b = g.bounds
    cu = [uv(*q) for q in g.exterior.coords]
    print(c['type'], 'area', round(g.area,2), 'u', round(min(q[0] for q in cu),2), round(max(q[0] for q in cu),2),
          'v', round(min(q[1] for q in cu),2), round(max(q[1] for q in cu),2))
print('core total', round(sum(g.area for _,g in cores),2))
