import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

DATA = json.loads(open('/home/agent/work/input.json').read())
TH = math.radians(-14.52)
C, S = math.cos(TH), math.sin(TH)
ORG = np.array([3.64, 8.33])
R = np.array([[C, S], [-S, C]])   # world->local

def to_local(p):
    p = np.asarray(p, dtype=float)
    return (p - ORG) @ R.T

def to_world(p):
    p = np.asarray(p, dtype=float)
    return p @ R + ORG

def W(p):
    q = to_world(p)
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

OUT = Polygon(DATA['outline'])
CORES = [Polygon(c['polygon']) if isinstance(c['polygon'], list) else Polygon(c['polygon']['exterior'], c['polygon']['holes']) for c in DATA['cores']]

def lp(poly):
    return Polygon([to_local(p) for p in poly.exterior.coords])

LOUT = lp(OUT)
LCORES = [lp(c) for c in CORES]

if __name__ == '__main__':
    print('outline local bounds', LOUT.bounds)
    print('outline local coords:')
    for p in LOUT.exterior.coords:
        print(round(p[0],3), round(p[1],3))
    for i, c in enumerate(LCORES):
        print('core', i, DATA['cores'][i]['type'], 'area', round(c.area,2), 'bounds', [round(v,3) for v in c.bounds])
        print('   ', [(round(p[0],2), round(p[1],2)) for p in c.exterior.coords])
    print('core total area', round(sum(c.area for c in LCORES),2))
