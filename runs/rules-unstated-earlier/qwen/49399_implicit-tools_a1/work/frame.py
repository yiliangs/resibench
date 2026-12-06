import json, numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
ang = 36.03
th = np.radians(ang)
R = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])

def to_local(p):
    q = np.array(p) @ R.T
    return q

def to_world(p):
    q = np.array(p) @ R
    return q

out = Polygon(to_local(D['outline']))
print('local bounds', out.bounds)
# shift so min = 0
b = out.bounds
shift = np.array([b[0], b[1]])
def L(p):
    return to_local(p) - shift
def W(p):
    return to_world(np.array(p) + shift)

outl = Polygon(L(D['outline']))
print('local outline area', outl.area, outl.bounds)
print('local outline vertices:')
print(np.round(np.array(outl.exterior.coords), 2).tolist())
for c in D['cores']:
    p = Polygon(L(c['polygon']))
    print(c['type'], np.round(p.bounds,2), round(p.area,2))
    print('  ', np.round(np.array(p.exterior.coords),2).tolist())
