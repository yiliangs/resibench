import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])
print('outline area', out.area, 'valid', out.is_valid)

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p['holes'])
    return Polygon(p)

cores = [core_poly(c) for c in D['cores']]
for c, p in zip(D['cores'], cores):
    print(c['type'], 'area', round(p.area,2), 'centroid', [round(v,2) for v in p.centroid.coords[0]])

s1 = np.array([17.02, 31.965])  # stair1 approx center
s2 = np.array([34.955, 16.33])
d = s2 - s1; d /= np.linalg.norm(d)
n = np.array([-d[1], d[0]])
print('d', d, 'n', n)

def uv(p):
    p = np.asarray(p)
    return np.array([np.dot(p - s1, d), np.dot(p - s1, n)])

V = np.array([uv(v) for v in D['outline']])
print('u range', V[:,0].min(), V[:,0].max())
print('v range', V[:,1].min(), V[:,1].max())
# bin by u, show v min/max
for lo in np.arange(-30, 32, 2.0):
    sel = V[(V[:,0]>=lo)&(V[:,0]<lo+2)]
    if len(sel):
        print(f'u {lo:6.1f}..{lo+2:5.1f}  v {sel[:,1].min():6.2f}..{sel[:,1].max():6.2f}  n={len(sel)}')

for c,p in zip(D['cores'], cores):
    ext = p.exterior.coords if hasattr(p,'exterior') else p.exterior.coords
    q = np.array([uv(v) for v in p.exterior.coords])
    print(c['type'], 'u', round(q[:,0].min(),2), round(q[:,0].max(),2), 'v', round(q[:,1].min(),2), round(q[:,1].max(),2))
