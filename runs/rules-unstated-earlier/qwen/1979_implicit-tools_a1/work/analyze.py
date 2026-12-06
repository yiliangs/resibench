import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
print('area', out.area, 'perim', out.length)

# long axis direction from the longest edges
edges = []
c = data['outline']
for i in range(len(c)):
    a = np.array(c[i]); b = np.array(c[(i+1) % len(c)])
    d = b - a
    edges.append((np.linalg.norm(d), d/np.linalg.norm(d), a, b))
edges.sort(key=lambda e: -e[0])
for L, d, a, b in edges[:8]:
    print(round(L,2), d.round(3), a, b)

u = edges[0][1]
if u[1] > 0: u = -u   # point down-right
v = np.array([-u[1], u[0]])
print('u', u.round(4), 'v', v.round(4))
M = np.array([u, v])
def rot(p):
    return (M @ np.array(p)).round(2)

print('outline rotated:')
print([list(rot(p)) for p in c])
print('cores rotated:')
for core in data['cores']:
    print(core['type'], [list(rot(p)) for p in core['polygon']], round(Polygon(core['polygon']).area,2))

pts = np.array([rot(p) for p in c])
print('s range', pts[:,0].min(), pts[:,0].max())
print('t range', pts[:,1].min(), pts[:,1].max())
