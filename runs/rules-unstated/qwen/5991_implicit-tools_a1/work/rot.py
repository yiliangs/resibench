import math, json
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import transform as sh_transform
from geom import OUTLINE, CORES

TH = math.radians(39.5)
C, S = math.cos(TH), math.sin(TH)

def to_uv(x, y):
    return (x*C + y*S, -x*S + y*C)

def to_xy(u, v):
    return (u*C - v*S, u*S + v*C)

def rot_poly(p):
    return sh_transform(lambda x, y, z=None: to_uv(x, y), p)

ROUT = rot_poly(OUTLINE)
RCORES = [rot_poly(c) for c in CORES]

if __name__ == '__main__':
    print('rot bounds', [round(v,2) for v in ROUT.bounds])
    print('rot outline:')
    for u, v in ROUT.exterior.coords:
        print(round(u,2), round(v,2))
    print('cores rot bounds:')
    for c in RCORES:
        print([round(v,2) for v in c.bounds], round(c.area,2))
    # cross sections
    import numpy as np
    us = np.arange(2, 50, 2.0)
    from shapely.geometry import LineString
    for u in us:
        ls = LineString([(u, -20), (u, 40)])
        inter = ROUT.intersection(ls)
        if inter.is_empty:
            print(u, 'empty'); continue
        segs = []
        geoms = [inter] if inter.geom_type=='LineString' else list(inter.geoms)
        for g in geoms:
            yy = [p[1] for p in g.coords]
            segs.append((round(min(yy),2), round(max(yy),2)))
        print(u, segs)
