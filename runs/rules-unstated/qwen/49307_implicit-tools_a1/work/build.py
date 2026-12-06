from geo import *
from shapely.geometry import box, Polygon, LineString, Point
from shapely.ops import transform as shp_transform, unary_union
import shapely, numpy as np, json, sys

def ab(g): return shapely.ops.transform(lambda x,y:(x*VA[0]+y*VA[1], x*UB[0]+y*UB[1]), g)
def xypt(a,b): return (a*VA[0]+b*UB[0], a*VA[1]+b*UB[1])
OUTab=ab(OUT)
C0=Polygon(ab(CORES[0]).exterior); C1=Polygon(ab(CORES[1]).exterior)
FAC=0.3
INNER=OUTab.buffer(-FAC)

CB=float(sys.argv[1]) if len(sys.argv)>1 else 32.0
A1=float(sys.argv[2]) if len(sys.argv)>2 else -1.9
A0=-11.73; A2=7.96
BT=21.0; R1=26.4; R2=29.4
def upoly(a0,a1): return INNER.intersection(box(a0,-100,a1,CB)).difference(C0).difference(C1)
U={0:upoly(-100,A0),2:upoly(A0,A1),3:upoly(A1,A2),1:upoly(A2,100)}

# rooms (a0,a1,b0,b1,type,unit)
R=[]
def room(a0,a1,b0,b1,t,u): R.append((a0,a1,b0,b1,t,u))
# unit0
room(-22.6,-18.3,BT,R1,'living',0); room(-18.3,-14.9,BT,R1,'bedroom',0); room(-14.9,-11.73,BT,R1,'bedroom',0)
room(-22.6,-18.3,R1,CB,'bedroom',0); room(-18.3,-14.9,R1,R2,'kitchen',0); room(-18.3,-14.9,R2,CB,'bathroom',0); room(-14.9,-11.73,R1,CB,'corridor',0)
# unit2
room(-11.73,-8.0,BT,R1,'living',2); room(-8.0,-4.9,BT,R1,'bedroom',2); room(-4.9,A1,BT,R1,'bedroom',2)
room(-11.73,-9.14,R1,28.6,'kitchen',2); room(-9.14,-5.5,R1,CB,'bathroom',2); room(-5.5,A1,R1,CB,'corridor',2)
# unit3
room(A1,1.6,BT,R1,'bedroom',3); room(1.6,4.7,BT,R1,'bedroom',3); room(4.7,7.96,BT,R1,'living',3)
room(A1,1.6,R1,CB,'corridor',3); room(1.6,5.36,R1,CB,'bathroom',3); room(5.36,7.96,R1,28.6,'kitchen',3)
# unit1
room(7.96,11.2,BT,R1,'bedroom',1); room(11.2,14.6,BT,R1,'bedroom',1); room(14.6,18.9,BT,R1,'living',1)
room(14.6,18.9,R1,CB,'bedroom',1); room(11.2,14.6,R1,R2,'kitchen',1); room(11.2,14.6,R2,CB,'bathroom',1); room(7.96,11.2,R1,CB,'corridor',1)

# explicit internal walls (a0,b0,a1,b1,t)
W=[]
def w(a0,b0,a1,b1,t=0.12): W.append(((a0,b0),(a1,b1),t))
# unit0
w(-18.3,BT,-18.3,CB); w(-14.9,BT,-14.9,CB); w(-22.6,R1,-11.73,R1); w(-18.3,R2,-14.9,R2)
# unit2
w(-8.0,BT,-8.0,R1); w(-4.9,BT,-4.9,R1); w(-11.73,R1,A1,R1); w(-9.14,R1,-9.14,CB); w(-5.5,R1,-5.5,CB); w(-11.73,28.6,-9.14,28.6)
# unit3
w(1.6,BT,1.6,CB); w(4.7,BT,4.7,R1); w(A1,R1,7.96,R1); w(5.36,R1,5.36,CB); w(5.36,28.6,7.96,28.6)
# unit1
w(11.2,BT,11.2,CB); w(14.6,BT,14.6,CB); w(7.96,R1,18.9,R1); w(11.2,R2,14.6,R2)
# demising
def dem(pts,t=0.15): W.append((pts[0],pts[-1],t)) if len(pts)==2 else W.extend([(pts[i],pts[i+1],t) for i in range(len(pts)-1)])
dem([(-22.6,CB),(18.9,CB)])
for A in (A0,A1,A2): dem([(A,BT),(A,CB)])
for C in (C0,C1):
    cs=list(C.exterior.coords)
    for i in range(len(cs)-1): W.append((cs[i],cs[i+1],0.15))

wall_geoms=[LineString([p,q]).buffer(t/2,cap_style=2) for p,q,t in W]
WU=unary_union(wall_geoms)
free=INNER.difference(WU).difference(C0).difference(C1)
comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.15]
labels=[]
for a0,a1,b0,b1,t,u in R:
    p=box(a0,b0,a1,b1).intersection(U[u])
    if p.area>0.4: labels.append((p.representative_point(),t,u))
CORR=INNER.difference(unary_union(list(U.values()))).difference(C0).difference(C1)
for g in (CORR.geoms if CORR.geom_type=='MultiPolygon' else [CORR]):
    if g.area>0.4: labels.append((g.representative_point(),'corridor',None))
net={0:0,1:0,2:0,3:0}; unmatched=[]; ra={}
for g in comps:
    found=None
    for c,t,u in labels:
        if g.contains(c): found=(t,u);break
    if found is None: unmatched.append((round(g.area,2),tuple(round(v,1) for v in g.representative_point().coords[0]))); continue
    t,u=found
    if u is not None: net[u]+=g.area; ra.setdefault(u,[]).append((t,round(g.area,1)))
print('CB',CB,'A1',A1,'gross',{k:round(v.area,1) for k,v in U.items()},'corr',round(CORR.area,1))
print('NET',{k:round(v,1) for k,v in net.items()},'target 0:104 1:105 2:87 3:87')
print('unmatched',len(unmatched),unmatched[:10])
for u in sorted(ra): print('unit',u,sorted(ra[u]))
labeled=sum(g.area for g in comps if any(g.contains(c) for c,_,_ in labels))
print('coverage',round((labeled+WU.intersection(OUTab).area+C0.area+C1.area)/OUTab.area*100,1))
