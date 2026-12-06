import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely import affinity
from geom import D, OUT, CORES

TH = 25.38
C, S = math.cos(math.radians(TH)), math.sin(math.radians(TH))
R = np.array([[C, S], [-S, C]])   # world -> local
Ri = R.T                          # local -> world

def to_local(p):
    a = np.asarray(p, dtype=float) @ R.T
    return a

def to_world(p):
    a = np.asarray(p, dtype=float) @ R
    return a

def r2(x):
    return [round(float(v), 2) for v in np.ravel(x)]

if __name__ == '__main__':
    loc = to_local(D['outline'])
    mn = loc.min(axis=0)
    print('local bounds', loc.min(axis=0), loc.max(axis=0))
    print('outline local (x=width dir, y=length dir):')
    for p in loc:
        print(f'  {p[0]:7.3f} {p[1]:8.3f}')
    for t, c in CORES:
        pl = to_local(np.array(c.exterior.coords))
        print(t, 'ext', [r2(p) for p in pl])
        for h in c.interiors:
            print('   hole', [r2(p) for p in to_local(np.array(h.coords))])
