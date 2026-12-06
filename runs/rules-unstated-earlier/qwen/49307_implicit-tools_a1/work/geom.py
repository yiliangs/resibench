import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
import numpy as np

DATA = json.load(open('/home/agent/work/input.json'))

def poly_of(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

OUTLINE = Polygon(DATA['outline'])
CORES = [poly_of(c['polygon']) for c in DATA['cores']]
PLATE = OUTLINE.area

# band frame: u along axis (NW), n across (NE)
O = np.array([30.86, 0.0])
d = np.array([0.0, 28.27]) - O
u = d / np.linalg.norm(d)
n = np.array([u[1], -u[0]])  # rotate u by -90 -> points NE? check
# u ~ (-0.737, 0.675); n = (0.675, 0.737) points NE. good
c0 = float(n @ O)

def to_frame(p):
    p = np.asarray(p, float)
    return np.array([u @ (p - O), n @ p - c0])

def to_xy(st):
    s, t = st
    return (float(u[0]*(u@O + s) + n[0]*(c0 + t)),
            float(u[1]*(u@O + s) + n[1]*(c0 + t)))

def frame_poly(pts):
    return Polygon([to_xy(p) for p in pts])

if __name__ == '__main__':
    print('plate', round(PLATE,2), 'u', u, 'n', n, 'c0', c0)
    print('outline frame coords:')
    for p in DATA['outline']:
        s,t = to_frame(p)
        print(f'  ({p[0]:6.2f},{p[1]:6.2f}) -> s={s:6.2f} t={t:6.2f}')
    for i,c in enumerate(CORES):
        print('core',i,'area',round(c.area,2))
        for p in list(c.exterior.coords):
            s,t=to_frame(p); print(f'   s={s:6.2f} t={t:6.2f}')
    fac = OUTLINE.difference(OUTLINE.buffer(-0.3))
    print('facade band area', round(fac.area,2))
    core_union = unary_union(CORES)
    print('core union area', round(core_union.area,2))
    print('free gross', round(PLATE - fac.area - core_union.area,2))
