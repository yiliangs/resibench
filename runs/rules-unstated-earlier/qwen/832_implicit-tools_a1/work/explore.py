import json, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = np.array(data['outline'])
poly = Polygon(outline)
print('area', poly.area)

# long edge direction from (15.25,0.42)->(10.25,6.88)
d = np.array([10.25-15.25, 6.88-0.42]); u = d/np.linalg.norm(d)
v = np.array([u[1], -u[0]])
print('u', u, 'v', v)

def to_st(p):
    p = np.asarray(p)
    return np.stack([p@u, p@v], axis=-1)

def to_xy(p):
    p = np.asarray(p)
    return p[...,0:1]*u + p[...,1:2]*v

st = to_st(outline)
print('s range', st[:,0].min(), st[:,0].max())
print('t range', st[:,1].min(), st[:,1].max())
for p, q in zip(st, np.roll(st,-1,axis=0)):
    print(f'({p[0]:7.2f},{p[1]:7.2f}) -> ({q[0]:7.2f},{q[1]:7.2f})  len {np.linalg.norm(q-p):5.2f}')

for c in data['cores']:
    cs = to_st(np.array(c['polygon']))
    print(c['type'], np.round(cs,2).tolist(), 'area', Polygon(cs).area)
