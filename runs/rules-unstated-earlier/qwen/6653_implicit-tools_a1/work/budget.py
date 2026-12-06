import json
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
d = np.array([6.16-8.25, 11.14-6.75]); d = d/np.linalg.norm(d)
e_v = d; e_u = np.array([d[1], -d[0]])
R = np.array([e_u, e_v])  # rows

def uv(poly):
    return Polygon(np.array(poly.exterior.coords)@R.T,
                   [np.array(h.coords)@R.T for h in poly.interiors])

O = uv(outline)
cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        P = Polygon(p['exterior'], p['holes'])
    else:
        P = Polygon(p)
    cores.append(uv(P))
C = unary_union(cores)
for f in (0.2, 0.25, 0.3):
    inner = O.buffer(-f, join_style=2)
    usable = inner.difference(C)
    print('facade', f, 'inner area', round(inner.area,2), 'usable (minus cores)', round(usable.area,2))
inner = O.buffer(-0.3, join_style=2)
print('interior bounds', inner.bounds)
print('perimeter', O.length)
# area of usable below v=6.75 and above v=11.13
from shapely.geometry import box
usable = inner.difference(C)
south = usable.intersection(box(-50,-50,50,6.75))
north = usable.intersection(box(-50,11.13,50,50))
mid = usable.intersection(box(-50,6.75,50,11.13))
print('south usable', south.area, 'north usable', north.area, 'mid usable', mid.area)
print('mid parts:')
try:
    for g in mid.geoms: print('  ', g.bounds, g.area)
except TypeError:
    print('  ', mid.bounds, mid.area)
