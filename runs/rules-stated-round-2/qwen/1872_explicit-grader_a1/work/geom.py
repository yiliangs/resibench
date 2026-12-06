import json, math
from shapely.geometry import Polygon, MultiPolygon, Point, LineString, box
from shapely.ops import unary_union, polygonize
import numpy as np

DATA = json.load(open('/home/agent/work/input.json'))

# local frame: origin at (0,31.64), u along strip (down-right), v across
o = np.array([0.0, 31.64])
u = np.array([23.77, -26.72]); u = u/np.linalg.norm(u)
v = np.array([-u[1], u[0]])
# ensure v points to top-right (positive t for (9.64,40.23))
if np.dot(np.array([9.64,40.23])-o, v) < 0:
    v = -v

def to_local(p):
    d = np.array(p)-o
    return (float(d@u), float(d@v))

def to_global(p):
    q = o + p[0]*u + p[1]*v
    return [round(float(q[0]),2), round(float(q[1]),2)]

outline = Polygon([to_local(p) for p in DATA['outline']])
print('outline local bounds', outline.bounds, 'area', outline.area)
print('outline local verts:')
for p in DATA['outline']:
    print('  ', [round(x,2) for x in to_local(p)])
cores = []
for c in DATA['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        g = Polygon([to_local(p) for p in poly['exterior']], [[to_local(p) for p in h] for h in poly.get('holes',[])])
    else:
        g = Polygon([to_local(p) for p in poly])
    cores.append((c['type'], g))
    print(c['type'], 'bounds', [round(x,2) for x in g.bounds], 'area', round(g.area,2))
    print('   verts', [[round(x,2) for x in to_local(p)] for p in (poly if isinstance(poly,list) else poly['exterior'])])

interior = outline.buffer(-0.3)
print('interior bounds', [round(x,2) for x in interior.bounds], 'area', round(interior.area,2))
core_union = unary_union([g for _,g in cores])
print('core total area', round(core_union.area,2))
free = interior.difference(core_union)
print('free area', round(free.area,2))
