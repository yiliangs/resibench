from geo import *
from shapely.geometry import box, Polygon, LineString, Point
from shapely.ops import transform as shp_transform, unary_union
import shapely, numpy as np, json

def ab(g): return shapely.ops.transform(lambda x,y:(x*VA[0]+y*VA[1], x*UB[0]+y*UB[1]), g)
def xypt(a,b): return (round(a*VA[0]+b*UB[0],2), round(a*VA[1]+b*UB[1],2))
OUTab=ab(OUT)
C0=Polygon(ab(CORES[0]).exterior); C1=Polygon(ab(CORES[1]).exterior)
FAC=0.3
INNER=OUTab.buffer(-FAC)
CB=32.0; A0=-11.73; A1=-1.9; A2=7.96
BT=21.0; R1=26.4; R2=29.4
def upoly(a0,a1): return INNER.intersection(box(a0,-100,a1,CB)).difference(C0).difference(C1)
U={0:upoly(-100,A0),2:upoly(A0,A1),3:upoly(A1,A2),1:upoly(A2,100)}

R=[]
def room(a0,a1,b0,b1,t,u): R.append((a0,a1,b0,b1,t,u))
# unit0 (4.5)
room(-22.6,-18.3,BT,R1,'living',0); room(-18.3,-14.9,BT,R1,'bedroom',0); room(-14.9,-11.73,BT,R1,'bedroom',0)
room(-22.6,-18.3,R1,CB,'bedroom',0); room(-18.3,-14.9,R1,R2,'kitchen',0); room(-18.3,-14.9,R2,CB,'bathroom',0); room(-14.9,-11.73,R1,CB,'corridor',0)
# unit2 (3.5)
room(-11.73,-8.0,BT,R1,'living',2); room(-8.0,-4.9,BT,R1,'bedroom',2); room(-4.9,A1,BT,R1,'bedroom',2)
room(-11.73,-9.14,R1,28.6,'storeroom',2); room(-9.14,-5.5,R1,R2,'kitchen',2); room(-9.14,-5.5,R2,CB,'bathroom',2); room(-5.5,A1,R1,CB,'corridor',2)
# unit3 (3.5)
room(A1,1.6,BT,R1,'bedroom',3); room(1.6,4.7,BT,R1,'bedroom',3); room(4.7,7.96,BT,R1,'living',3)
room(5.36,7.96,R1,28.6,'storeroom',3); room(1.6,5.36,R1,R2,'kitchen',3); room(1.6,5.36,R2,CB,'bathroom',3); room(A1,1.6,R1,CB,'corridor',3)
# unit1 (4.5)
room(7.96,11.2,BT,R1,'bedroom',1); room(11.2,14.6,BT,R1,'bedroom',1); room(14.6,18.9,BT,R1,'living',1)
room(14.6,18.9,R1,CB,'bedroom',1); room(11.2,14.6,R1,R2,'kitchen',1); room(11.2,14.6,R2,CB,'bathroom',1); room(7.96,11.2,R1,CB,'corridor',1)

W=[]
def w(a0,b0,a1,b1,t=0.12): W.append(((a0,b0),(a1,b1),t))
# unit0
w(-18.3,BT,-18.3,CB); w(-14.9,BT,-14.9,CB); w(-22.6,R1,-11.73,R1); w(-18.3,R2,-14.9,R2)
# unit2
w(-8.0,BT,-8.0,R1); w(-4.9,BT,-4.9,R1); w(-11.73,R1,A1,R1); w(-9.14,R1,-9.14,CB); w(-5.5,R1,-5.5,CB); w(-11.73,28.6,-9.14,28.6); w(-9.14,R2,-5.5,R2)
# unit3
w(1.6,BT,1.6,CB); w(4.7,BT,4.7,R1); w(A1,R1,7.96,R1); w(5.36,R1,5.36,CB); w(5.36,28.6,7.96,28.6); w(1.6,R2,5.36,R2)
# unit1
w(11.2,BT,11.2,CB); w(14.6,BT,14.6,CB); w(7.96,R1,18.9,R1); w(11.2,R2,14.6,R2)
# demising / corridor / stairs
W.append(((-22.6,CB),(18.9,CB),0.15))
for A in (A0,A1,A2): W.append(((A,BT),(A,CB),0.15))
for C in (C0,C1):
    cs=list(C.exterior.coords)
    for i in range(len(cs)-1): W.append((cs[i],cs[i+1],0.15))

# doors (a,b,width,kind) on wall centrelines
D=[]
def door(a,b,wd,k): D.append((a,b,wd,k))
# unit0 entrance + rooms
door(-13.3,CB,1.0,'entrance'); door(-13.3,R1,0.85,'room'); door(-14.9,27.9,0.85,'room'); door(-16.6,R2,0.75,'room')
door(-14.9,23.7,0.85,'room'); door(-18.3,23.7,0.85,'room'); door(-20.4,R1,0.85,'room')
# unit2
door(-3.7,CB,1.0,'entrance'); door(-3.7,R1,0.85,'room'); door(-5.5,27.9,0.85,'room'); door(-7.3,R2,0.75,'room')
door(-9.14,27.5,0.8,'room'); door(-8.0,23.7,0.85,'room'); door(-4.9,23.7,0.85,'room'); door(-8.6,R1,0.85,'room')
# unit3
door(0.0,CB,1.0,'entrance'); door(0.0,R1,0.85,'room'); door(1.6,27.9,0.85,'room'); door(3.5,R2,0.75,'room')
door(5.36,27.5,0.8,'room'); door(1.6,23.7,0.85,'room'); door(4.7,23.7,0.85,'room'); door(5.0,R1,0.85,'room')
# unit1
door(9.6,CB,1.0,'entrance'); door(9.6,R1,0.85,'room'); door(11.2,27.9,0.85,'room'); door(12.9,R2,0.75,'room')
door(11.2,23.7,0.85,'room'); door(14.6,23.7,0.85,'room'); door(16.7,R1,0.85,'room')

wall_geoms=[LineString([p,q]).buffer(t/2,cap_style=2) for p,q,t in W]
WU=unary_union(wall_geoms)
free=INNER.difference(WU).difference(C0).difference(C1)
comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.15]
labels=[]
for a0,a1,b0,b1,t,u in R:
    p=box(a0,b0,a1,b1).intersection(U[u])
    if p.area>0.4: labels.append([p.representative_point(),t,u])
# corridor: label free comps in corridor zone
for g in comps:
    c=g.representative_point()
    if c.y>CB+0.05 and not any(g.contains(l[0]) for l in labels):
        labels.append([c,'corridor',None])
net={0:0,1:0,2:0,3:0}; unmatched=[]; ra={}; comp_of={}
for i,g in enumerate(comps):
    found=None
    for l in labels:
        if g.contains(l[0]): found=l;break
    if found is None:
        c=g.representative_point()
        if c.y>CB+0.05:
            nl=[c,'corridor',None]
        else:
            uu=None
            for k,v in U.items():
                if v.contains(c): uu=k;break
            nl=[c,'corridor',uu]
        labels.append(nl); found=nl
        unmatched.append((round(g.area,2),tuple(round(v,1) for v in c.coords[0])))
    t,u=found[1],found[2]; comp_of[i]=(t,u)
    if u is not None: net[u]+=g.area; ra.setdefault(u,[]).append((t,round(g.area,1)))
print('NET',{k:round(v,1) for k,v in net.items()},'target 0:104 1:105 2:87 3:87')
print('unmatched',len(unmatched),unmatched[:10])
for u in sorted(ra): print('unit',u,sorted(ra[u]))
labeled=sum(g.area for i,g in enumerate(comps) if i in comp_of)
print('coverage',round((labeled+WU.intersection(OUTab).area+C0.area+C1.area)/OUTab.area*100,1))

# connectivity: door adjacency graph
def comp_at(pt):
    for i,g in enumerate(comps):
        if g.contains(pt): return i
    return None
import collections
adj=collections.defaultdict(set)
for a,b,wd,k in D:
    # find wall direction near door to offset perpendicular
    best=None;bd=1e9
    for p,q,t in W:
        L=LineString([p,q]); d=L.distance(Point(a,b))
        if d<bd: bd=d;best=(p,q)
    (x0,y0),(x1,y1)=best; dx,dy=x1-x0,y1-y0; ln=np.hypot(dx,dy); nx,ny=-dy/ln,dx/ln
    c1=comp_at(Point(a+nx*0.25,b+ny*0.25)); c2=comp_at(Point(a-nx*0.25,b-ny*0.25))
    if c1 is not None and c2 is not None: adj[c1].add(c2); adj[c2].add(c1)
    else: print('DOOR not spanning',a,b,c1,c2)
# entrance comps
ent=set()
for a,b,wd,k in D:
    if k=='entrance':
        for i,g in enumerate(comps):
            if g.distance(Point(a,b))<0.3: ent.add(i)
# BFS from corridor comps
start=[i for i,(t,u) in comp_of.items() if u is None]
seen=set(start); st=list(start)
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y);st.append(y)
bad=[(i,comp_of[i]) for i in comp_of if i not in seen and comp_of[i][1] is not None]
print('rooms not connected to corridor:',bad)

# export JSON in xy
def seg_xy(p,q): return [list(xypt(*p)),list(xypt(*q))]
walls=[]
for p,q,t in W:
    walls.append({"path":[list(xypt(*p)),list(xypt(*q))],"thickness":t})
labels_out=[{"at":list(xypt(l[0].x,l[0].y)),"type":l[1],**({"unit":l[2]} if l[2] is not None else {})} for l in labels]
doors_out=[{"at":list(xypt(a,b)),"width":wd,"kind":k} for a,b,wd,k in D]
out={"facade":FAC,"walls":walls,"labels":labels_out,"doors":doors_out}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote layout.json: walls',len(walls),'labels',len(labels_out),'doors',len(doors_out))
