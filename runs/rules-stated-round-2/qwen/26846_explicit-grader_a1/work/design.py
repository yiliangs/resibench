import json, math
from shapely.geometry import Polygon, Point, LineString, MultiPoint
from shapely.ops import unary_union
from frame import to_global, to_local, data
from build import build

outline=Polygon(data['outline']); core=Polygon(data['cores'][0]['polygon'])
loc_outline=Polygon([to_local(p) for p in data['outline']])
loc_core=Polygon([to_local(p) for p in data['cores'][0]['polygon']])
loc_inter=loc_outline.buffer(-0.3).difference(loc_core)
def R(u0,v0,u1,v1): return Polygon([(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
def union(*ps): return unary_union(ps)
S={}
def add(n,p,t,u): S[n]=(p,t,u)
# ===== UNIT 0 =====
add('u0_bed2',R(0.3,0.3,3.9,4.6),'bedroom',0)
add('u0_liv',R(3.9,0.3,10.16,4.6),'living',0)
add('u0_bed1',union(R(0.3,4.6,3.9,8.8),R(-1.38,5.53,0.3,8.8)),'bedroom',0)
add('u0_kit',R(3.9,4.6,6.89,6.8),'kitchen',0)
add('u0_hall',union(R(6.89,4.6,8.29,8.8),R(3.9,6.8,6.89,8.8)),'corridor',0)
add('u0_stor',R(8.29,4.6,10.16,6.4),'storeroom',0)
add('u0_bath',R(8.29,6.4,10.16,8.8),'bathroom',0)
# ===== PUBLIC CORRIDOR =====
add('pub',union(R(2.2,8.8,8.29,10.38),R(8.29,8.8,10.34,10.38)),'corridor',None)
# ===== UNIT 1 =====
add('u1_bed1',R(0.3,16.8,3.9,21.55),'bedroom',1)
add('u1_bed2',R(3.9,16.8,6.5,21.55),'bedroom',1)
add('u1_liv',R(6.5,16.8,10.16,21.55),'living',1)
add('u1_bed3',union(R(-1.38,12.5,0.3,17.5),R(0.3,12.5,2.2,15.7)),'bedroom',1)
add('u1_hall',union(R(0.3,15.7,6.89,16.8),R(6.89,10.38,8.29,16.8)),'corridor',1)
add('u1_kit',R(8.29,15.0,10.16,16.8),'kitchen',1)
add('u1_bath1',R(4.2,12.97,6.89,15.7),'bathroom',1)
add('u1_stor5',R(8.29,12.97,10.16,15.0),'storeroom',1)
add('u1_bath3',R(2.2,10.38,6.89,12.97),'bathroom',1)
add('u1_stor1',R(2.2,12.97,4.2,15.7),'storeroom',1)
add('u1_bath4',union(R(-1.38,9.0,0.3,12.5),R(0.3,9.0,2.2,12.5)),'bathroom',1)

OPEN={('u0_kit','u0_liv'),('u1_kit','u1_liv')}
# connections that get a door: (a,b,width,kind)
CONN=[('u0_hall','pub',1.0,'entrance'),('u1_hall','pub',1.0,'entrance'),
 ('u0_hall','u0_liv',0.9,'room'),('u0_hall','u0_kit',0.9,'room'),
 ('u0_hall','u0_stor',0.9,'room'),('u0_hall','u0_bath',0.9,'room'),
 ('u0_hall','u0_bed1',0.9,'room'),('u0_liv','u0_bed2',0.9,'room'),
 ('u1_hall','u1_kit',0.9,'room'),('u1_hall','u1_bath1',0.9,'room'),
 ('u1_hall','u1_stor5',0.9,'room'),('u1_hall','u1_bath3',0.9,'room'),
 ('u1_hall','u1_liv',0.9,'room'),
 ('u1_hall','u1_bed1',0.9,'room'),('u1_hall','u1_bed2',0.9,'room'),
 ('u1_hall','u1_bed3',0.9,'room'),
 ('u1_stor1','u1_bed3',0.9,'room'),('u1_bath4','u1_bath3',0.9,'room'),
 ('u1_bath4','pub',0.9,'room')]

def shared_edge(a,b):
    pa=S[a][0]; pb=S[b][0]
    inter=pa.boundary.intersection(pb.boundary)
    # collect longest line segment
    best=None;bl=0
    geoms=inter.geoms if hasattr(inter,'geoms') else [inter]
    for g in geoms:
        if g.geom_type=='LineString' and g.length>bl:
            bl=g.length;best=g
        elif g.geom_type=='MultiLineString':
            for gg in g.geoms:
                if gg.length>bl: bl=gg.length;best=gg
    if best is None: return None
    c=best.interpolate(0.5,normalized=True)
    return (c.x,c.y),bl

def classify(n1,n2):
    if n1 is None or n2 is None: return None
    if n1=='core' or n2=='core': return 0.2
    if n1=='unused' or n2=='unused': return 0.12
    a=S[n1][2]; b=S[n2][2]
    if a!=b: return 0.2
    if tuple(sorted((n1,n2))) in {tuple(sorted(x)) for x in OPEN}: return 0.0
    return 0.12
def neighbor(pt):
    p=Point(pt)
    for n,(poly,t,u) in S.items():
        if poly.contains(p): return n
    if loc_core.contains(p): return 'core'
    if not loc_outline.contains(p): return None
    return 'unused'
segs={}
def add_seg(a,b,t):
    if t is None: return
    k=tuple(sorted([tuple(round(c,3) for c in a),tuple(round(c,3) for c in b)]))
    if k in segs: segs[k]=0 if (segs[k]==0 or t==0) else max(segs[k],t)
    else: segs[k]=t
# node all boundaries together so segments align across neighbours
allb=unary_union([p.boundary for (p,t,u) in S.values()]+[loc_core.boundary])
lines=allb.geoms if hasattr(allb,'geoms') else [allb]
for g in lines:
    if g.geom_type!='LineString': continue
    cs=list(g.coords)
    for i in range(len(cs)-1):
        a=cs[i]; b=cs[i+1]
        if Point(a).distance(Point(b))<1e-6: continue
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        dx=b[0]-a[0]; dy=b[1]-a[1]; L=math.hypot(dx,dy)
        nx=-dy/L*0.05; ny=dx/L*0.05
        n1=neighbor((mid[0]+nx,mid[1]+ny)); n2=neighbor((mid[0]-nx,mid[1]-ny))
        if {n1,n2}=={'core','pub'}:   # open stair access from corridor
            continue
        add_seg(a,b,classify(n1,n2))
W=[]
for (a,b),t in segs.items():
    ga=to_global(a); gb=to_global(b)
    if math.hypot(ga[0]-gb[0],ga[1]-gb[1])<0.03: continue
    if ga==gb: continue
    W.append(([list(a),list(b)],t))
# labels at clipped interior representative point
LBL=[]
for n,(poly,t,u) in S.items():
    cp=poly.intersection(loc_inter)
    p=cp.representative_point()
    LBL.append(((p.x,p.y),t,u))
# doors from connections
D=[]
for a,b,w,k in CONN:
    se=shared_edge(a,b)
    if se is None:
        print('NO SHARED EDGE',a,b); continue
    pt,bl=se
    if bl<w+0.1: print('short edge',a,b,bl)
    D.append((pt,w,k))
json.dump(build(W,LBL,D),open('layout.json','w'),indent=1)
print('walls',len(W),'labels',len(LBL),'doors',len(D))
