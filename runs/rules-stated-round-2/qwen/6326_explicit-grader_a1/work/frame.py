import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
out = np.array(D['outline'])
# long right edge direction
a = np.array([11.59, 0.0]); b = np.array([26.66, 45.29])
u = (b - a) / np.linalg.norm(b - a)
v = np.array([u[1], -u[0]])  # perpendicular, points right-down
R = np.array([u, v])  # rows: s = along, t = perp
def fwd(p):
    p = np.asarray(p)
    return p @ R.T
def inv(q):
    q = np.asarray(q)
    return q @ R

if __name__ == '__main__':
    print('u', u, 'v', v)
    o = fwd(out)
    print('outline in (s,t):')
    for p, q in zip(out, o):
        print(f'{p[0]:7.2f} {p[1]:7.2f}   ->  s={q[0]:7.3f} t={q[1]:7.3f}')
    print('bounds s', o[:,0].min(), o[:,0].max(), 't', o[:,1].min(), o[:,1].max())
    poly = Polygon(o)
    print('area', poly.area)
    for c in D['cores']:
        co = fwd(np.array(c['polygon']))
        print(c['type'], 's range', co[:,0].min(), co[:,0].max(), 't range', co[:,1].min(), co[:,1].max())
        print(np.round(co,3).tolist())
