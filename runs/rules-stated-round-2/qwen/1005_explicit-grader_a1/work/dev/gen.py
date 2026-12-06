import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
sys.path.insert(0,'/home/agent/work/dev')
from model import xy, st, OUT, CORE_U, CORES, simulate

FACADE=0.18
T_INT=0.12; T_DEM=0.18; T_CORE=0.14; T_BAL=0.22
def P(pts): return Polygon([xy(p) for p in pts])
rooms=[]
def add(u,t,pts):
    rooms.append({'u':u,'t':t,'pts':pts,'poly':P(pts)})

# ---------------- U0 (2.5) southwest ----------------
add(0,'bedroom',[(8.4,5.73),(9.6,5.73),(9.6,6.9),(12.2,6.9),(12.2,11.2),(8.4,11.2)])
add(0,'living',[(6.7,5.73),(8.4,5.73),(8.4,11.2),(4.8,11.2),(4.8,6.9),(6.7,6.9)])
add(0,'kitchen',[(2.8,5.73),(4.45,5.73),(4.45,6.9),(4.8,6.9),(4.8,9.6),(2.8,9.6)])
add(0,'bathroom',[(2.8,9.6),(4.8,9.6),(4.8,12.22),(2.8,12.22)])
add(0,'corridor',[(4.8,11.2),(12.2,11.2),(12.2,12.22),(4.8,12.22)])
# ---------------- U2 (3.5) northwest ----------------
add(2,'bedroom',[(-1.69,6.9),(2.8,6.9),(2.8,7.2),(1.66,7.2),(1.66,11.3),(-1.69,11.3)])
add(2,'bedroom',[(-1.69,11.3),(1.66,11.3),(1.66,15.5),(-1.69,15.5)])
add(2,'corridor',[(1.66,7.2),(2.8,7.2),(2.8,15.5),(1.66,15.5)])
add(2,'bathroom',[(-1.69,15.5),(1.0,15.5),(1.0,19.19),(-1.69,19.19)])
add(2,'living',[(1.0,15.5),(5.0,15.5),(5.0,19.19),(1.0,19.19)])
add(2,'kitchen',[(5.0,15.5),(7.04,15.5),(7.04,19.19),(5.0,19.19)])
add(2,'dining',[(2.8,12.22),(7.04,12.22),(7.04,15.5),(2.8,15.5)])
add(2,'balcony',[(-2.85,9.03),(-1.69,9.03),(-1.69,11.8),(-2.85,11.8)])
# ---------------- U1 (4.5) east ----------------
add(1,'kitchen',[(14.18,6.9),(17.6,6.9),(17.6,9.6),(14.18,9.6)])
add(1,'bathroom',[(15.7,9.6),(17.6,9.6),(17.6,12.22),(15.7,12.22)])
add(1,'bathroom',[(14.81,13.79),(16.5,13.79),(16.5,15.5),(14.81,15.5)])
add(1,'corridor',[(14.18,9.6),(15.7,9.6),(15.7,12.22),(17.6,12.22),(17.6,12.8),(18.21,12.8),(18.21,13.79),(14.18,13.79)])
add(1,'living',[(17.6,6.9),(21.86,6.9),(21.86,12.8),(17.6,12.8)])
add(1,'bedroom',[(11.41,13.79),(14.81,13.79),(14.81,19.19),(11.41,19.19)])
add(1,'bedroom',[(16.5,13.79),(18.21,13.79),(18.21,19.19),(14.81,19.19),(14.81,15.5),(16.5,15.5)])
add(1,'bedroom',[(18.21,12.8),(21.0,12.8),(21.0,19.19),(18.21,19.19)])
add(1,'balcony',[(21.86,10.17),(23.0,10.17),(23.0,12.95),(21.86,12.95)])
# public corridors
add(None,'corridor',[(12.2,9.6),(14.18,9.6),(14.18,12.22),(12.2,12.22)])
add(None,'corridor',[(7.04,15.24),(8.83,15.24),(8.83,19.19),(7.04,19.19)])

outline_ext = OUT.exterior
def on_outline(mid): return outline_ext.distance(Point(mid)) < 0.02
def on_core(mid): return CORE_U.boundary.distance(Point(mid)) < 0.02
def room_at(pt):
    p=Point(pt)
    for r in rooms:
        if r['poly'].covers(p): return r
    return None
def key(a,b):
    a=tuple(round(v,3) for v in a); b=tuple(round(v,3) for v in b)
    return frozenset([a,b])
segs={}
for r in rooms:
    pts=[xy(p) for p in r['pts']]
    n=len(pts)
    for i in range(n):
        a=pts[i]; b=pts[(i+1)%n]
        if Point(a).distance(Point(b))<1e-6: continue
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        k=key(a,b)
        info=segs.setdefault(k,{'a':a,'b':b,'rooms':set(),'outline':on_outline(mid),'core':on_core(mid)})
        info['rooms'].add(id(r))
W=[]
def addw(a,b,th):
    W.append({"path":[[round(a[0],2),round(a[1],2)],[round(b[0],2),round(b[1],2)]],"thickness":th})
for k,info in segs.items():
    a,b=info['a'],info['b']
    if info['outline']: continue
    us=set(r['u'] for r in rooms if id(r) in info['rooms'])
    if info['core']:
        if None in us: continue  # public corridor opens onto stair/core
        addw(a,b,T_CORE); continue
    ts=set(r['t'] for r in rooms if id(r) in info['rooms'])
    if 'balcony' in ts: th=T_BAL
    elif len(info['rooms'])>=2 and len(us)>1: th=T_DEM
    else: th=T_INT
    addw(a,b,th)
addw(xy((11.41,19.19)),xy((11.74,19.19)),T_INT)
addw(xy((7.04,19.19)),xy((8.83,19.19)),T_INT)

labels=[]
def lab(u,t,p): labels.append({"at":[round(xy(p)[0],2),round(xy(p)[1],2)],"type":t,**({"unit":u} if u is not None else {})})
lab(0,'bedroom',(10.3,9.0)); lab(0,'living',(6.7,9.0)); lab(0,'kitchen',(3.9,8.0))
lab(0,'bathroom',(3.9,11.0)); lab(0,'corridor',(8.5,11.7))
lab(2,'bedroom',(0.0,9.0)); lab(2,'bedroom',(0.0,13.5)); lab(2,'corridor',(2.2,12.0))
lab(2,'bathroom',(-0.3,17.3)); lab(2,'living',(3.0,17.3)); lab(2,'kitchen',(6.0,17.3))
lab(2,'dining',(4.5,13.8)); lab(2,'balcony',(-2.27,10.4))
lab(1,'kitchen',(16.6,8.2)); lab(1,'bathroom',(16.6,11.0)); lab(1,'bathroom',(15.6,14.6))
lab(1,'corridor',(16.8,12.5)); lab(1,'living',(19.7,9.5))
lab(1,'bedroom',(13.1,16.5)); lab(1,'bedroom',(17.3,17.0)); lab(1,'bedroom',(19.6,16.5))
lab(1,'balcony',(22.4,11.5))
lab(None,'corridor',(13.2,11.0)); lab(None,'corridor',(7.5,17.5))

doors=[]
def door(p,wd,k): doors.append({"at":[round(xy(p)[0],2),round(xy(p)[1],2)],"width":wd,"kind":k})
door((11.0,12.22),1.0,'entrance')
door((7.04,12.8),1.0,'entrance')
door((14.18,11.0),0.95,'entrance')
door((10.0,11.2),0.9,'room')
door((6.5,11.2),0.9,'room')
door((4.8,11.7),0.9,'room')
door((4.8,8.0),1.0,'room')
door((1.66,7.6),0.9,'room')
door((1.66,11.5),0.9,'room')
door((2.8,13.0),0.9,'room')
door((2.2,15.5),0.9,'room')
door((1.0,17.0),0.9,'room')
door((5.0,17.0),0.9,'room')
door((4.0,15.5),0.9,'room')
door((-1.69,10.4),0.9,'room')
door((15.7,11.0),0.9,'room')
door((15.6,13.79),0.9,'room')
door((14.5,13.79),0.9,'room')
door((17.3,13.79),0.9,'room')
door((18.21,13.3),0.9,'room')
door((17.6,8.0),1.0,'room')
door((17.6,11.0),0.9,'room')
door((21.86,11.5),0.9,'room')

out={"facade":FACADE,"walls":W,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
res,comps,free=simulate(None,W,labels,doors,facade=FACADE)
tot={}
for l,p in res:
    a=p.area if p else 0
    u=l.get('unit','-')
    print(u,l['type'],round(a,2))
    if u!='-': tot[u]=tot.get(u,0)+a
print('nets',{k:round(v,1) for k,v in tot.items()})
claimed=unary_union([p for _,p in res if p])
print('unused',round(free.difference(claimed).area,2),'coverage',round((OUT.area-free.difference(claimed).area)/OUT.area,4))
