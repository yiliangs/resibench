import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, MultiPolygon, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

OUTLINE = poly(DATA['outline'])
CORES = [poly(c['polygon']) for c in DATA['cores']]

# rotation: main axis slope ~0.4555
THETA = math.atan2(4.30, 9.44)
C, S = math.cos(THETA), math.sin(THETA)
R = np.array([[C, S], [-S, C]])   # rotate by -THETA

def fwd(pt):
    v = R @ np.array(pt)
    return [round(v[0], 4), round(v[1], 4)]

def inv(pt):
    v = R.T @ np.array(pt)
    return [round(v[0], 2), round(v[1], 2)]

def fwd_poly(p):
    ext = [fwd(q) for q in p.exterior.coords]
    holes = [[fwd(q) for q in h.coords] for h in p.interiors]
    return Polygon(ext, holes)

if __name__ == '__main__':
    print('theta deg', math.degrees(THETA))
    o = fwd_poly(OUTLINE)
    print('rotated outline bounds', o.bounds, 'area', o.area)
    print('rotated outline:')
    for q in o.exterior.coords:
        print([round(q[0],2), round(q[1],2)])
    for i, c in enumerate(CORES):
        rc = fwd_poly(c)
        print('core', i, DATA['cores'][i]['type'], 'bounds', [round(v,2) for v in rc.bounds], 'area', round(rc.area,2))
        print('  ext', [[round(q[0],2), round(q[1],2)] for q in rc.exterior.coords])
        for h in rc.interiors:
            print('  hole', [[round(q[0],2), round(q[1],2)] for q in h.coords])
