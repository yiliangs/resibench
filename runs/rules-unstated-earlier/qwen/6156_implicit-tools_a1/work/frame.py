import math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union, transform as shp_transform
import floor

TH = math.atan(0.121)
C, S = math.cos(TH), math.sin(TH)
OX, OY = 10.37, 0.0


def w(u, v):
    return (OX + C * u - S * v, S * u + C * v)


def f(x, y):
    dx, dy = x - OX, y - OY
    return (C * dx + S * dy, -S * dx + C * dy)


def poly_to_frame(p):
    return Polygon([f(x, y) for x, y in p.exterior.coords])


def r2(p):
    return [round(p[0], 2), round(p[1], 2)]


def wall_uv(pts, t):
    return {'path': [r2(w(u, v)) for u, v in pts], 'thickness': t}


def label_uv(u, v, typ, unit=None):
    d = {'at': r2(w(u, v)), 'type': typ}
    if unit is not None:
        d['unit'] = unit
    return d


def door_uv(u, v, width, kind):
    return {'at': r2(w(u, v)), 'width': width, 'kind': kind}


if __name__ == '__main__':
    inner = poly_to_frame(floor.usable(0.3))
    cores = [poly_to_frame(c) for c in floor.CORES]
    free = inner.difference(unary_union(cores))
    print('frame bounds outline', poly_to_frame(floor.OUTLINE).bounds)
    for i, c in enumerate(cores):
        print('core', i, floor.INP['cores'][i]['type'], [round(x, 2) for x in c.bounds])
        print('   ', [(round(a, 2), round(b, 2)) for a, b in c.exterior.coords])
    print('v-scan (u intervals), facade 0.3')
    for i in range(0, 84):
        v = i * 0.5
        g = free.intersection(LineString([(-20, v), (30, v)]))
        if g.is_empty:
            continue
        segs = []
        for part in (g.geoms if g.geom_type == 'MultiLineString' else [g]):
            us = [p[0] for p in part.coords]
            segs.append('%.2f..%.2f' % (min(us), max(us)))
        print('%5.1f  %s' % (v, '   '.join(segs)))
