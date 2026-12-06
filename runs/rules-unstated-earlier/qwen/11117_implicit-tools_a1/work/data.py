import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

DATA = json.loads(open('/home/agent/work/input.json').read())

OUT = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]

# local frame: e1 across the width (bottom edge direction), e2 along the length
O = np.array([29.96, 0.07])
e1 = np.array([42.35 - 29.96, 7.76 - 0.07]); e1 /= np.linalg.norm(e1)
e2 = np.array([-e1[1], e1[0]])
R = np.array([e1, e2])   # rows

def to_local(pts):
    pts = np.atleast_2d(np.asarray(pts, dtype=float))
    return (pts - O) @ R.T

def to_global(pts):
    pts = np.atleast_2d(np.asarray(pts, dtype=float))
    return pts @ R + O

def L(poly):
    if poly.geom_type == 'Polygon':
        return Polygon(to_local(poly.exterior.coords), [to_local(h.coords) for h in poly.interiors])
    raise ValueError(poly.geom_type)

OUTL = L(OUT)
CORESL = [L(c) for c in CORES]

if __name__ == '__main__':
    print('plate area', OUT.area, OUTL.area)
    print('outline local bounds', OUTL.bounds)
    print('--- outline local vertices (u,v) ---')
    for u, v in to_local(DATA['outline']):
        print(f'{u:7.2f} {v:7.2f}')
    print('--- cores ---')
    for c, cl in zip(DATA['cores'], CORESL):
        print(c['type'], 'area', round(cl.area, 2), 'bounds', tuple(round(x, 2) for x in cl.bounds))
        print('   ', [(round(u, 2), round(v, 2)) for u, v in to_local(c['polygon'])])
