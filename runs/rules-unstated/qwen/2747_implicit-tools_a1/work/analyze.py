import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('outline area', outline.area, 'valid', outline.is_valid)

# axis from staircase long edges
import numpy as np
d = np.array([10.08-17.9, 25.83-11.39]); d = d/np.linalg.norm(d)
u = d; v = np.array([u[1], -u[0]])
print('u', u, 'v', v)

def st(p):
    p = np.array(p)
    return (float(p@u), float(p@v))
def xy(s, t):
    p = s*u + t*v
    return (float(p[0]), float(p[1]))

pts = [st(p) for p in data['outline']]
ss = [p[0] for p in pts]; tt = [p[1] for p in pts]
print('s range', min(ss), max(ss))
print('t range', min(tt), max(tt))
for p, q in zip(data['outline'], pts):
    print(p, '->', round(q[0],2), round(q[1],2))

print('\nCORES:')
for c in data['cores']:
    poly = Polygon(c['polygon'])
    cs = [st(p) for p in c['polygon']]
    smin = min(p[0] for p in cs); smax = max(p[0] for p in cs)
    tmin = min(p[1] for p in cs); tmax = max(p[1] for p in cs)
    print(c['type'], 'area %.2f'%poly.area, 's [%.2f, %.2f] t [%.2f, %.2f]'%(smin,smax,tmin,tmax))
