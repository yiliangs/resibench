import json, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import split
D=json.load(open('/home/agent/work/input.json'))
O=Polygon(D['outline'])
TH=23.7
def mk(o,deg,flip=False):
    t=math.radians(deg); eU=np.array([math.cos(t),math.sin(t)]); eV=np.array([-math.sin(t),math.cos(t)])
    if flip: eV=-eV
    o=np.array(o,float)
    return lambda p: (float((np.array(p)-o)@eU), float((np.array(p)-o)@eV))
A=mk((14.61,0.0),TH); B=mk((0.0,37.08),TH,True)
sl=LineString([(7.43,18.7),(16.92,23.33),(23.54,25.87)])
p0=np.array([7.43,18.7]);p1=np.array([16.92,23.33]);p2=np.array([23.54,25.87])
q0=p0+(p0-p1)/np.linalg.norm(p0-p1)*3; q2=p2+(p2-p1)/np.linalg.norm(p2-p1)*3
parts=split(O,LineString([tuple(q0),(16.92,23.33),tuple(q2)]))
low,up=sorted(parts.geoms,key=lambda g:g.centroid.y)
print('LOWER frame 23.7:')
for p in low.exterior.coords:
    u,v=A(p)
    if abs(u)>1e-9: print(f'  ({u:6.2f},{v:6.2f})')
print('UPPER frame 23.7:')
for p in up.exterior.coords:
    u,v=B(p); print(f'  ({u:6.2f},{v:6.2f})')
print('cores lower:', [(D['cores'][i]['type'],[tuple(round(x,2) for x in A(p)) for p in D['cores'][i]['polygon']]) for i in (1,3)])
print('cores upper:', [(D['cores'][i]['type'],[tuple(round(x,2) for x in B(p)) for p in D['cores'][i]['polygon']]) for i in (0,2)])
