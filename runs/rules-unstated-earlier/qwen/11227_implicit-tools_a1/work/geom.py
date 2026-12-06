import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
outline = D['outline']

# rotation frame: a along band (upper-left -> lower-right), b across
import numpy as np
P0 = np.array([9.77, 49.02])
P1 = np.array([41.79, 7.41])
a = (P1 - P0); a = a / np.linalg.norm(a)
b = np.array([-a[1], a[0]])
# choose b so that v increases toward the (0,41.63)->(9.66,49.05) end cap side
O = np.array([0.19, 41.77])

def uv(p):
    d = np.array(p) - O
    return (float(d @ a), float(d @ b))

def xy(u, v):
    p = O + u * a + v * b
    return (float(p[0]), float(p[1]))

if __name__ == '__main__':
    print('a', a, 'b', b)
    poly = Polygon(outline)
    print('area', poly.area)
    print('--- outline in (u,v) ---')
    for p in outline:
        u, v = uv(p)
        print(f'{p}  ->  ({u:7.3f}, {v:7.3f})')
    print('--- cores in (u,v) ---')
    for c in D['cores']:
        print(c['type'])
        for p in c['polygon']:
            u, v = uv(p)
            print(f'   {p} -> ({u:7.3f}, {v:7.3f})')
        cp = Polygon(c['polygon'])
        cu, cv = uv(cp.centroid.coords[0])
        print('   centroid uv', round(cu,3), round(cv,3), 'area', round(cp.area,3))
