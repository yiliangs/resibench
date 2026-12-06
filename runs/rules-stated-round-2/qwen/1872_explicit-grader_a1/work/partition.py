import json, math
import numpy as np
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
o = np.array([0.0, 31.64])
u = np.array([23.77, -26.72]); u = u/np.linalg.norm(u)
v = np.array([-u[1], u[0]])
if np.dot(np.array([9.64,40.23])-o, v) < 0: v = -v
def to_local(p):
    d = np.array(p)-o; return (float(d@u), float(d@v))
def to_global(p):
    q = o + p[0]*u + p[1]*v; return [round(float(q[0]),2), round(float(q[1]),2)]

outline = Polygon([to_local(p) for p in DATA['outline']])
interior = outline.buffer(-0.3)
cores=[]
for c in DATA['cores']:
    poly=c['polygon']
    g=Polygon([to_local(p) for p in poly]) if isinstance(poly,list) else Polygon([to_local(p) for p in poly['exterior']])
    cores.append((c['type'],g))
coreU=unary_union([g for _,g in cores])
free=interior.difference(coreU)

# partition by vertical cuts at s = boundaries
def shell_areas(bounds):
    # bounds: list of s cuts including 0 and 42.35
    areas=[]
    for i in range(len(bounds)-1):
        strip=box(bounds[i],-1,bounds[i+1],14)
        a=free.intersection(strip).area
        areas.append(a)
    return areas

# stair centers
b=[0,7.26,None,21.17,None,35.09,42.35]
targets=[67,74,65,67,66,74]
# solve b2,b4
import itertools
best=None
for b2 in np.arange(12.0,16.0,0.05):
    for b4 in np.arange(26.0,31.0,0.05):
        bb=[0,7.26,b2,21.17,b4,35.09,42.35]
        ar=shell_areas(bb)
        # net ~ area - 10 interior walls
        net=[a-10 for a in ar]
        err=sum(((n-t)/t)**2 for n,t in zip(net,targets))
        if best is None or err<best[0]:
            best=(err,b2,b4,ar,net)
print('best',best[0],'b2',round(best[1],2),'b4',round(best[2],2))
print('shell areas',[round(a,1) for a in best[3]])
print('net est',[round(a,1) for a in best[4]])
print('targets',targets)
print('pct',[round(100*(n-t)/t,1) for n,t in zip(best[4],targets)])
