import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize, split

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])

u = np.array([0.5352, -0.8448])
v = np.array([0.8448, 0.5352])
A0, B0 = -19.01, 12.04

def toAB(p):
    p = np.asarray(p, dtype=float)
    return np.array([float(u @ p) - A0, float(v @ p) - B0])

def toXY(ab):
    ab = np.asarray(ab, dtype=float)
    a, b = ab[0] + A0, ab[1] + B0
    return np.array([u[0]*a + v[0]*b, u[1]*a + v[1]*b])

def r2(p):
    return [round(float(p[0]), 2), round(float(p[1]), 2)]

OUT_AB = Polygon([toAB(p) for p in DATA['outline']])
CORES_AB = [Polygon([toAB(p) for p in c['polygon']]) for c in DATA['cores']]

if __name__ == '__main__':
    print('outline AB:')
    for p in OUT_AB.exterior.coords:
        print('  %.2f %.2f' % p)
    print('cores AB:')
    for c, core in zip(CORES_AB, DATA['cores']):
        print(' ', core['type'], 'area %.2f' % c.area, ['%.2f,%.2f' % p for p in c.exterior.coords])
    print('bounds', OUT_AB.bounds)
