import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
p0 = np.array([9.11,43.15]); p1 = np.array([45.94,9.61])
d = (p1-p0)/np.linalg.norm(p1-p0); n = np.array([-d[1], d[0]])
def from_uv(u,v):
    q = p0 + u*d + v*n
    return (float(q[0]), float(q[1]))
outline = Polygon(data['outline'])
FAC=0.3
interior = outline.buffer(-FAC, join_style=2)
core_solids=[]
for c in data['cores']:
    poly=c['polygon']; ext=poly['exterior'] if isinstance(poly,dict) else poly
    core_solids.append(Polygon(ext))
avail = interior.difference(unary_union(core_solids))

def z(u0,u1,v0,v1):
    pts=[from_uv(u,v) for u,v in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]]
    return Polygon(pts).intersection(avail).area

# structure params
u5=10.6      # unit5 east wall
u3=40.3      # unit3 west wall
Tm=24.3      # MidA/MidB boundary
uw2=29.0     # S2 west edge
vb=-6.8      # landing bottom / south band top
print('unit5 west-full (excl tab)', round(z(0.15,u5,-14,1),1))
print('west tab', round(z(-4,0.15,-9,-3.4),1))
print('unit3 east-full (excl tab)', round(z(u3,50,-14,1),1))
print('east tab', round(z(49.7,54,-9,-3.4),1))
print('MidA full', round(z(15.63,Tm,-14,1),1))
print('MidB north part', round(z(Tm,34.88,-14,vb),1))
print('MidB south part', round(z(Tm,uw2,-14,vb),1))
print('S1 unit0', round(z(u5,15.63,-14,vb),1))
print('S2 unit2', round(z(uw2,u3,-14,vb),1))
print('L1', round(z(u5,15.63,vb,-5.33),1))
print('L2', round(z(34.88,u3,vb,-4.77),1))
