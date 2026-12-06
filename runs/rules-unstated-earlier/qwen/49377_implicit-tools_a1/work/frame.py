import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

d = json.load(open('/home/agent/work/input.json'))
ang = math.radians(50.0)
U = np.array([math.cos(ang), math.sin(ang)])
V = np.array([-math.sin(ang), math.cos(ang)])
M = np.array([U, V])   # local = M @ global

def to_local(p):
    return M @ np.array(p)

def to_global(p):
    return M.T @ np.array(p)

def poly_local(g):
    if isinstance(g, dict):
        ext = [to_local(p) for p in g['exterior']]
        holes = [[to_local(p) for p in h] for h in g['holes']]
        return Polygon(ext, holes)
    return Polygon([to_local(p) for p in g])

out = Polygon(d['outline'])
ol = Polygon([to_local(p) for p in d['outline']])
print('local outline bounds', [round(v,3) for v in ol.bounds])
print('outline local coords:')
for p in ol.exterior.coords:
    print('  ', round(p[0],3), round(p[1],3))
print()
for i,c in enumerate(d['cores']):
    pl = poly_local(c['polygon'])
    print(i, c['type'], 'area', round(pl.area,2), 'bounds', [round(v,3) for v in pl.bounds])
    print('   ', [(round(p[0],2), round(p[1],2)) for p in pl.exterior.coords])
    for h in pl.interiors:
        print('   hole', [(round(p[0],2), round(p[1],2)) for p in h.coords])
