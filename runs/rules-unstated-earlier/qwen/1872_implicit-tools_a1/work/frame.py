import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])

# local frame: u along the long axis (from top-left end towards bottom-right end),
# v across the bar.
p0 = np.array([0.0, 31.64])
p1 = np.array([28.11, 0.0])
d = p1 - p0
d = d / np.linalg.norm(d)
eu = d
ev = np.array([-d[1], d[0]])   # rotate +90 -> points to upper-right side
R = np.array([eu, ev])         # rows

def to_local(pts):
    a = np.asarray(pts, dtype=float)
    return (a - p0) @ R.T

def to_global(pts):
    a = np.asarray(pts, dtype=float)
    return a @ R + p0

def poly_local(p):
    return Polygon(to_local(p.exterior.coords), [to_local(h.coords) for h in p.interiors])

OUTL = poly_local(OUT)
CORES = []
for c in D['cores']:
    pg = c['polygon']
    if isinstance(pg, dict):
        g = Polygon(pg['exterior'], pg.get('holes', []))
    else:
        g = Polygon(pg)
    CORES.append((c['type'], g, poly_local(g)))

if __name__ == '__main__':
    print('outline area', OUT.area, OUTL.area)
    print('local bounds', OUTL.bounds)
    print('outline local:')
    for x, y in to_local(OUT.exterior.coords):
        print('  %.3f %.3f' % (x, y))
    for i, (t, g, l) in enumerate(CORES):
        print(i, t, 'area %.2f' % g.area, 'bounds', tuple(round(v, 3) for v in l.bounds))
        print('   ', [(round(x, 2), round(y, 2)) for x, y in l.exterior.coords])
