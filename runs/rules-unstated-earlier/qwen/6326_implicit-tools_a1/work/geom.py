import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])

# rotated frame: u along long axis (right edge), n across
p0 = np.array([11.59, 0.0]); p1 = np.array([26.66, 45.29])
u = (p1 - p0) / np.linalg.norm(p1 - p0)
n = np.array([u[1], -u[0]])
# origin: bottom-left corner (0,3.84); t measured from main left facade line
org = np.array([0.0, 3.84])
t0 = (np.array([3.32, 13.87]) - org) @ n  # main left facade t offset ~0

def to_st(p):
    d = np.asarray(p) - org
    return np.array([d @ u, d @ n - t0])

def to_xy(s, t):
    return org + s * u + (t + t0) * n

if __name__ == '__main__':
    print('u', u, 'n', n, 't0', t0)
    print('outline st bounds:')
    sts = [to_st(p) for p in DATA['outline']]
    for p, st in zip(DATA['outline'], sts):
        print(p, np.round(st, 3))
    for c in DATA['cores']:
        print(c['type'], [np.round(to_st(p), 3).tolist() for p in c['polygon']])
    print('plate area', outline.area)
    for f in (0.3, 0.25):
        interior = outline.buffer(-f, join_style=2)
        print('facade', f, 'interior area', interior.area)
    cores = unary_union([Polygon(c['polygon']) for c in DATA['cores']])
    print('core area', cores.area)
    print('interior minus cores (0.3):', outline.buffer(-0.3, join_style=2).difference(cores).area)
