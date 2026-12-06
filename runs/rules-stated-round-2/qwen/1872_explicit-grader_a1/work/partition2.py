import json, math
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
DATA = json.load(open('/home/agent/work/input.json'))
o = np.array([0.0, 31.64]); u = np.array([23.77, -26.72]); u=u/np.linalg.norm(u)
v = np.array([-u[1], u[0]])
if np.dot(np.array([9.64,40.23])-o, v)<0: v=-v
def to_local(p):
    d=np.array(p)-o; return (float(d@u),float(d@v))
outline=Polygon([to_local(p) for p in DATA['outline']]); interior=outline.buffer(-0.3)
cores=[Polygon([to_local(p) for p in c['polygon']]) for c in DATA['cores']]
free=interior.difference(unary_union(cores))
# cumulative area A(s)
ss=np.arange(0,42.36,0.01)
A=[0.0]
for i in range(1,len(ss)):
    A.append(A[-1]+free.intersection(box(ss[i-1],-1,ss[i],14)).area)
A=np.array(A)
def area(a,b):
    return float(np.interp(b,ss,A)-np.interp(a,ss,A))
targets=[67,74,65,67,66,74]; W=7.0
best=None
for b1 in np.arange(6.2,8.3,0.2):
 for b2 in np.arange(12.5,16.5,0.2):
  for b3 in np.arange(20.2,22.2,0.2):
   for b4 in np.arange(26.5,30.5,0.2):
    for b5 in np.arange(34.0,36.2,0.2):
     bb=[0,b1,b2,b3,b4,b5,42.35]; ar=[area(bb[i],bb[i+1]) for i in range(6)]; net=[a-W for a in ar]
     pct=[(n-t)/t for n,t in zip(net,targets)]
     if max(abs(p) for p in pct)>0.085: continue
     err=sum(p*p for p in pct)
     if best is None or err<best[0]: best=(err,bb,ar,net,pct)
print('err',round(best[0],4))
print('bounds',[round(x,2) for x in best[1]])
print('shell',[round(a,1) for a in best[2]])
print('net',[round(a,1) for a in best[3]])
print('pct',[round(100*p,1) for p in best[4]])
