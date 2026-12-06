import json
from geo import O,C,glob,loc
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
f=0.45
W=[] # (path,t)
def w(p,t=0.12): W.append((p,t))
# demising / core
w([(3.0,10.27),(11.5,10.27)],0.24)
w([(-1.2,13.09),(11.5,13.09)],0.24)
# unit 1 south
w([(0.2,5.92),(6.96,5.92)])
w([(6.96,5.92),(10.4,5.92)],0)
w([(4.0,0.2),(4.0,5.92)])
w([(3.0,5.92),(3.0,10.26)])
w([(3.6,10.27),(3.6,13.09)],0.24)
w([(-1.5,9.0),(3.0,9.0)])
w([(5.0,5.92),(5.0,10.27)])
w([(6.96,5.92),(6.96,10.27)])
w([(5.0,7.54),(6.96,7.54)])
# unit 0 north
w([(3.66,17.34),(10.3,17.34)])
w([(-0.3,17.6),(3.66,17.6)],0)
w([(3.66,16.04),(3.66,21.7)])
w([(3.66,13.09),(3.66,16.04)],0)
w([(3.66,16.04),(6.56,16.04)])
w([(6.56,13.09),(6.56,16.04)])
w([(8.4,13.09),(8.4,17.34)])
w([(6.9,17.34),(6.9,21.7)])
L=[((6,11.7),'corridor',None),
((2,3),'bedroom',1),((7,3),'living',1),((8.6,8),'kitchen',1),((0.8,7.5),'bedroom',1),((1,11.0),'bedroom',1),
((4,8),'corridor',1),((5.9,9),'bathroom',1),((5.9,6.7),'bathroom',1),
((1.5,15),'living',0),((1.5,19.5),'dining',0),((5,14.5),'kitchen',0),((7.4,15),'corridor',0),((9.3,15),'bathroom',0),
((5.3,19.5),'bedroom',0),((8.4,19.5),'bedroom',0)]
D=[((7.45,13.09),1.0,'entrance'),((4.3,10.27),1.0,'entrance'),
((3.0,9.6),0.8,'room'),((3.0,7.5),0.8,'room'),((3.5,5.92),0.75,'room'),((4.5,5.92),0.8,'room'),((5.0,9.0),0.8,'room'),((5.0,6.75),0.7,'room'),
((3.66,16.69),0.9,'room'),((5.3,17.34),0.8,'room'),((7.6,17.34),0.8,'room'),((8.4,15.0),0.8,'room')]
out={"facade":f,
 "walls":[{"path":[list(glob(p)) for p in pa],"thickness":t} for pa,t in W],
 "labels":[dict(at=list(glob(p)),type=ty,**({"unit":u} if u is not None else {})) for p,ty,u in L],
 "doors":[{"at":list(glob(p)),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
# check
P=Polygon(O); inner=P.buffer(-f,join_style=2)
walls=[LineString(pa).buffer(t/2,cap_style=2,join_style=2) for pa,t in [( [glob(p) for p in pa],t) for pa,t in W] if t>0]
lines=[LineString([glob(p) for p in pa]) for pa,t in W]
solid=unary_union(walls+[Polygon(C)])
free=inner.difference(solid).difference(unary_union([l.buffer(0.001,cap_style=2) for (pa,t),l in zip(W,lines) if t==0]))
# split by zero lines
import shapely
faces=list(free.geoms)
tot={}
for p,ty,u in L:
    pt=Point(glob(p)); fs=[g for g in faces if g.contains(pt)]
    a=fs[0].area if fs else None
    print(u,ty,round(a,2) if a else 'NONE')
    if a: tot[u]=tot.get(u,0)+a
print({k:round(v,1) for k,v in tot.items()})
print('unlabeled faces',[round(g.area,2) for g in faces if not any(g.contains(Point(glob(p))) for p,_,_ in L) and g.area>0.05])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(10,10))
for g in faces: ax.fill(*g.exterior.xy,alpha=0.3)
ax.plot(*P.exterior.xy,'k'); ax.fill(*Polygon(C).exterior.xy,'gray')
for g in walls: ax.fill(*g.exterior.xy,'k')
for p,ty,u in L: q=glob(p); ax.text(q[0],q[1],f"{ty[:4]}{u}",fontsize=7,ha='center')
for p,wd,k in D: q=glob(p); ax.plot(q[0],q[1],'ro' if k=='entrance' else 'go')
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=80)
