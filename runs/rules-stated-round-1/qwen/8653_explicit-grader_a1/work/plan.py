import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
data=json.load(open('input.json'))
th=-9.75
c=math.cos(math.radians(th)); s=math.sin(math.radians(th))
def xy(u,v): return (c*u - s*v, s*u + c*v)
def r2(p): return [round(p[0],2),round(p[1],2)]
def rect(u0,v0,u1,v1): return Polygon([xy(u0,v0),xy(u1,v0),xy(u1,v1),xy(u0,v1)])
out=Polygon(data['outline']); FAC=0.35; R=out.buffer(-FAC)
cores=[]
for core in data['cores']:
    p=core['polygon']
    if isinstance(p,dict): p=p['exterior']
    cores.append(Polygon(p))
CU=unary_union(cores)
VB=10.2; VS=14.62; VN=17.83; VT=19.13
# parameters
x2=11.0; pw=26.7; m=36.0; cw=9.47; ce=46.54; u4n=21.0; u4w=19.13
corr=rect(cw,VN,ce,VT)
unused=unary_union([rect(43.96,u4w,49.0,22.4), rect(30.1,17.23,43.96,VN), rect(43.96,VB,46.0,VS)])

# rooms: unit -> list of (u0,v0,u1,v1,type)
rooms={
2:[(1.5,VB,11.0,VS,'living'),(-1.5,VB,1.5,12.4,'kitchen'),(-1.5,12.4,0.5,VS,'bathroom'),(0.5,12.4,2.5,VS,'corridor')],
0:[(-1.5,VS,2.0,17.0,'bathroom'),(2.0,VS,4.0,17.0,'corridor'),(4.0,VS,7.83,17.0,'kitchen'),
   (-1.5,17.0,2.0,22.4,'bedroom'),(2.0,17.0,9.47,22.4,'living')],
1:[(11.0,VB,15.0,13.3,'bedroom'),(15.0,VB,19.5,13.3,'bedroom'),(19.5,VB,22.0,13.3,'storeroom'),
   (22.0,VB,26.7,13.3,'kitchen'),(11.0,13.3,13.5,VN,'bathroom'),(13.5,13.3,15.0,VN,'corridor'),
   (15.0,13.3,26.7,VN,'living')],
3:[(26.7,VB,30.1,VS,'corridor'),(30.1,VB,33.4,17.23,'living'),(33.4,VB,m,13.5,'kitchen'),(33.4,13.5,m,17.23,'bathroom')],
5:[(m,VB,40.5,17.23,'living'),(40.5,VB,43.96,13.5,'kitchen'),(40.5,13.5,43.96,15.3,'bathroom'),(40.5,15.3,43.96,17.23,'corridor')],
4:[(46.0,VB,49.0,VS,'corridor'),(49.0,VB,53.0,VS,'living'),(53.0,VB,57.5,VS,'bedroom'),
   (51.0,VS,53.0,16.0,'corridor'),(49.0,VS,51.0,16.0,'bathroom'),(48.19,VS,49.0,18.6,'corridor'),(49.0,16.0,53.0,22.12,'bedroom'),
   (53.0,VS,57.5,17.0,'kitchen'),(53.0,17.0,57.5,22.12,'bathroom')],
}
# open connections (zero-thickness shared edges) pairs of (unit,typeA,typeB)
open_pairs={(2,'living','kitchen'),(0,'kitchen','living'),(1,'kitchen','living'),
            (3,'living','kitchen'),(5,'living','kitchen'),(4,'kitchen','living')}

def edge_key(a,b):
    a=r2(xy(*a)); b=r2(xy(*b))
    return tuple(sorted([tuple(a),tuple(b)]))

walls={}  # key -> (path_uv, thickness)
def add_wall(p0,p1,t):
    k=edge_key(p0,p1)
    if k in walls:
        walls[k]=(walls[k][0], max(walls[k][1],t))
    else:
        walls[k]=((p0,p1),t)

# room edges
for u,rl in rooms.items():
    for (u0,v0,u1,v1,typ) in rl:
        edges=[((u0,v0),(u1,v0)),((u1,v0),(u1,v1)),((u1,v1),(u0,v1)),((u0,v1),(u0,v0))]
        for a,b in edges:
            add_wall(a,b,0.12)
# open pairs -> set thickness 0 on shared edge
for (u,ta,tb) in open_pairs:
    ra=[r for r in rooms[u] if r[4]==ta]; rb=[r for r in rooms[u] if r[4]==tb]
    for A in ra:
        for B in rb:
            # find shared edge
            for a,b in [((A[0],A[1]),(A[2],A[1])),((A[2],A[1]),(A[2],A[3])),((A[2],A[3]),(A[0],A[3])),((A[0],A[3]),(A[0],A[1]))]:
                for cc,d in [((B[0],B[1]),(B[2],B[1])),((B[2],B[1]),(B[2],B[3])),((B[2],B[3]),(B[0],B[3])),((B[0],B[3]),(B[0],B[1]))]:
                    if edge_key(a,b)==edge_key(cc,d):
                        walls[edge_key(a,b)]=((a,b),0.0)
# demising walls (unit boundaries) thickness 0.2
dem=[((x2,9.8),(x2,VS)),((26.7,9.8),(26.7,VN)),((pw,9.8),(pw,VS)),((30.1,9.8),(30.1,17.23)),
     ((m,9.8),(m,17.23)),((43.96,9.8),(43.96,17.23)),((11.0,VS),(11.0,13.5)),
     ((7.83,VS),(7.83,17.0)),((9.47,17.0),(9.47,22.4)),((2.0,17.0),(2.0,22.4))]
for a,b in dem: add_wall(a,b,0.2)
# corridor walls
add_wall((cw,VN),(ce,VN),0.1)
for a,b in [((cw,VN),(cw,VT)),((ce,VN),(ce,VT))]:
    add_wall(a,b,0.2)
# core rings
for cp in cores:
    cs=list(cp.exterior.coords)
    for i in range(len(cs)-1):
        a=cs[i]; b=cs[i+1]
        # convert to uv
        au=(c*a[0]+s*a[1], -s*a[0]+c*a[1]); bu=(c*b[0]+s*b[1], -s*b[0]+c*b[1])
        add_wall(au,bu,0.15)

# build shapely wall bands
bands=[]
for (p0,p1),t in walls.values():
    if t<=0: continue
    ln=LineString([xy(*p0),xy(*p1)])
    bands.append(ln.buffer(t/2, cap_style=2))
WB=unary_union(bands)
free=R.difference(CU).difference(WB).difference(corr.intersection(R)).difference(unused)
# components
comps=[]
if free.geom_type=='Polygon': comps=[free]
else: comps=list(free.geoms)
# assign labels
labels=[]
for u,rl in rooms.items():
    for (u0,v0,u1,v1,typ) in rl:
        if u==4 and typ=='corridor' and v0==VS and v1==VT: continue
        labels.append((( (u0+u1)/2,(v0+v1)/2 ),typ,u))
labels.append((((cw+ce)/2,(VN+VT)/2),'corridor',None))
net={u:0.0 for u in rooms}
report=[]
for comp in comps:
    if comp.area<0.3: continue
    pt=comp.representative_point()
    match=None
    for (lp,typ,u) in labels:
        if comp.contains(Point(xy(*lp))):
            match=(typ,u); break
    if match is None:
        pp=pt; uu=c*pp.x+s*pp.y; vv=-s*pp.x+c*pp.y; report.append(('UNLABELED',round(comp.area,2),round(uu,2),round(vv,2))); continue
    typ,u=match
    report.append((u,typ,round(comp.area,2)))
    if u is not None: net[u]+=comp.area
print("components:",len(comps))
for r in sorted(report,key=lambda x:str(x[0])): print(r)
tgt={0:64,1:97,2:47,3:47,4:97,5:47}
print("NET:")
for u in sorted(net): print(u,round(net[u],1),'tgt',tgt[u],'ok',0.9*tgt[u]<=net[u]<=1.1*tgt[u])
covered=unary_union([c for c in comps]).area+CU.intersection(R).area+corr.intersection(R).area+WB.intersection(R).area+unused.intersection(R).area
print("coverage approx", round(covered/out.area*100,1))
print("unused area", round(R.difference(unary_union(comps)).difference(CU).difference(WB).difference(corr).area,2))

# explicit open-connection segments (zero thickness)
open_segs=[((4.0,17.0),(7.83,17.0)),((22.0,13.3),(26.7,13.3)),((1.5,VB),(1.5,12.4)),
           ((33.4,VB),(33.4,13.5)),((40.5,VB),(40.5,13.5))]
for a,b in open_segs:
    walls[edge_key(a,b)]=((a,b),0.0)
# split overlapping collinear walls so open span is truly zero
def split_open(a,b):
    horiz=abs(a[1]-b[1])<1e-6
    lo,hi=sorted([a[0],b[0]]) if horiz else sorted([a[1],b[1]])
    line=a[1] if horiz else a[0]
    new={}
    for k,((p0,p1),th) in walls.items():
        if th==0: new[k]=((p0,p1),th); continue
        h2=abs(p0[1]-p1[1])<1e-6
        if h2!=horiz: new[k]=((p0,p1),th); continue
        l2=p0[1] if horiz else p0[0]
        if abs(l2-line)>1e-6: new[k]=((p0,p1),th); continue
        x0,x1=sorted([p0[0],p1[0]]) if horiz else sorted([p0[1],p1[1]])
        if x1<=lo+1e-6 or x0>=hi-1e-6: new[k]=((p0,p1),th); continue
        # overlap -> keep remainders
        if x0<lo-1e-6:
            q0=(x0,line) if horiz else (line,x0); q1=(lo,line) if horiz else (line,lo)
            new[edge_key(q0,q1)]=((q0,q1),th)
        if x1>hi+1e-6:
            q0=(hi,line) if horiz else (line,hi); q1=(x1,line) if horiz else (line,x1)
            new[edge_key(q0,q1)]=((q0,q1),th)
    walls.clear(); walls.update(new)
for a,b in open_segs: split_open(a,b)
# entrance doors on actual core edges (xy computed from stair polygons)
stair=[Polygon(c['polygon']) for c in data['cores'] if c['type']=='staircase']
def edge_pt(poly,u_target=None,v_target=None,v_hint=None):
    cs=list(poly.exterior.coords)
    best=None
    for i in range(len(cs)-1):
        a=cs[i]; b=cs[i+1]
        au=(c*a[0]+s*a[1],-s*a[0]+c*a[1]); bu=(c*b[0]+s*b[1],-s*b[0]+c*b[1])
        if u_target is not None and abs(au[1]-bu[1])<0.3:  # horizontal-ish edge (south/north face)
            if min(au[0],bu[0])-0.01<=u_target<=max(au[0],bu[0])+0.01:
                if v_hint is not None and abs((au[1]+bu[1])/2-v_hint)>0.5: continue
                f=(u_target-au[0])/(bu[0]-au[0]); return (a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1]))
        if v_target is not None and abs(au[0]-bu[0])<0.3:
            if min(au[1],bu[1])-0.01<=v_target<=max(au[1],bu[1])+0.01:
                f=(v_target-au[1])/(bu[1]-au[1]); return (a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1]))
    return None
# stair order in data: index2 stair1(u9.47), index5 stair3(u43.96), index13 stair2(u25.89)
s1=stair[0]; s3=stair[1]; s2=stair[2]
ent=[]
ent.append((xy(9.47,18.4),1.0,'entrance'))          # U0 corridor
ent.append((xy(20.0,17.83),1.0,'entrance'))         # U1 corridor
p=edge_pt(s1,u_target=10.5,v_hint=14.63); pu=(c*p[0]+s*p[1],-s*p[0]+c*p[1]); ent.append((xy(pu[0],pu[1]-0.05),1.0,'entrance'))
p=edge_pt(s2,u_target=27.5,v_hint=14.66); pu=(c*p[0]+s*p[1],-s*p[0]+c*p[1]); ent.append((xy(pu[0],pu[1]-0.05),1.0,'entrance'))
p=edge_pt(s3,u_target=46.2,v_hint=14.62); pu=(c*p[0]+s*p[1],-s*p[0]+c*p[1]); ent.append((xy(pu[0],pu[1]-0.05),1.0,'entrance'))
p=edge_pt(s3,v_target=16.0); pu=(c*p[0]+s*p[1],-s*p[0]+c*p[1]); ent.append((xy(pu[0]-0.05,pu[1]),1.0,"entrance"))
# corridor to staircase openings
for (st,u_t) in [(s1,10.7),(s2,27.2),(s3,45.3)]:
    p=edge_pt(st,u_target=u_t,v_hint=17.82)
    if p:
        pu=(c*p[0]+s*p[1],-s*p[0]+c*p[1]); ent.append((xy(pu[0],pu[1]+0.05),1.2,'room'))
room_doors=[
 # U2
 (2.5,13.5),(0.5,13.5),
 # U0
 (3.0,17.0),(2.0,15.8),(4.0,15.8),(2.0,19.0),
 # U1
 (15.0,15.5),(13.5,15.5),(14.2,13.3),(17.0,13.3),(20.7,13.3),
 # U3
 (30.1,12.0),(33.4,15.5),
 # U5
 (40.5,16.3),(42.0,15.3),
 # U4
 (49.0,12.0),(53.0,12.0),(49.0,17.5),(51.0,15.3),(53.0,15.3),(53.0,19.0),(52.0,14.62),(48.6,14.62),
]
doors=[{"at":r2(p),"width":w,"kind":k} for (p,w,k) in ent]
for (u,v) in room_doors:
    doors.append({"at":r2(xy(u,v)),"width":0.85,"kind":"room"})
out_json={"facade":FAC,
 "walls":[{"path":[r2(xy(*p0)),r2(xy(*p1))],"thickness":round(t,2)} for (p0,p1),t in walls.values()],
 "labels":[{"at":r2(xy(*lp)),"type":typ,**({"unit":u} if u is not None else {})} for (lp,typ,u) in labels],
 "doors":doors}
json.dump(out_json,open('layout.json','w'))
print("wrote",len(out_json['walls']),"walls",len(labels),"labels",len(doors),"doors")
