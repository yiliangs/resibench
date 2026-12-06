import json, math, copy
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import build as b

P = copy.deepcopy(b.P)
P.update(uL=12.0, uR=25.8, vfl=0.8, z0n=5.1, z1n=5.1)
M = 37.8  # mirror axis u=18.9
def mir(p): return (M-p[0], p[1])

# structural walls
W = list(b.walls(P))  # list of (path,t)
doors = []  # (uv point, width, kind)
labels = []  # (uv point, type, unit)

def addw(path,t): W.append((path,t))
def addd(pt,w,k): doors.append((pt,w,k))
def addl(pt,t,u): labels.append((pt,t,u))

# ---------- UNIT 0 rooms ----------
vT=P['vT']; bandN=P['bandN']; bandS=P['bandS']; uL=P['uL']
# doors
addd((uL,9.35),1.0,'entrance')
addd((8.5,vT),0.85,'room')   # bedroom-hall
addd((11.4,vT),0.85,'room')  # living-hall
addd((15.6,12.3),0.85,'room')# living-kitchen
addd((10.8,7.2),0.8,'room')  # bath-hall
# labels
addl((8.5,12.3),'bedroom',0)
addl((13.0,12.3),'living',0)
addl((17.2,12.3),'kitchen',0)
addl((10.8,9.3),'corridor',0)   # hall lower
addl((10.8,6.1),'bathroom',0)
# ---------- UNIT 2 rooms ----------
cE=P['coreE']; midE=P['midE']; uR=P['uR']; vfl=P['vfl']; vB=P['vB']; vbot=P['vbot']; vext=P['vext']; us=P['usplit']; extE=P['extE']
# doors
addd((24.6,vB),1.0,'entrance')
addd((24.6,3.4),0.85,'room')   # hall-kitchen
addd((24.6,vfl),0.85,'room')   # kitchen-living
addd((23.0,vbot),0.85,'room')  # living-bedroom
addd((23.7,4.5),0.8,'room')    # hall-bath
addd((23.7,6.4),0.8,'room')    # hall-store
# labels
addl((25.0,-1.2),'living',2)
addl((21.9,-4.3),'bedroom',2)
addl((23.6,2.0),'kitchen',2)
addl((22.6,4.5),'bathroom',2)
addl((22.6,6.4),'storeroom',2)
addl((24.6,6.0),'corridor',2)  # hall

# mirror unit0 -> unit1, unit2 -> unit3
internal0 = [([(10.6,vT),(10.6,bandN)],0.12),([(15.6,vT),(15.6,bandN)],0.12),
             ([(6.55,vT),(uL,vT)],0.12),([(9.57,7.2),(uL,7.2)],0.12)]
internal2 = [([(cE,3.4),(uR,3.4)],0.12),([(23.7,3.4),(23.7,vB)],0.12),
             ([(cE,5.6),(23.7,5.6)],0.12),([(cE,7.2),(23.7,7.2)],0.12),
             ([(cE,vfl),(midE,vfl)],0.12),([(21.68,vbot),(24.94,vbot)],0.12)]
for path,t in internal0:
    addw(path,t)
    addw([mir(p) for p in path],t)
for path,t in internal2:
    addw(path,t)
    addw([mir(p) for p in path],t)
# mirror doors/labels for unit1 (from unit0) and unit3 (from unit2)
doors0=[((uL,9.35),1.0,'entrance'),((8.5,vT),0.85,'room'),((11.4,vT),0.85,'room'),((15.6,12.3),0.85,'room'),((10.8,7.2),0.8,'room')]
labels0=[((8.5,12.3),'bedroom',0),((13.0,12.3),'living',0),((17.2,12.3),'kitchen',0),((10.8,9.3),'corridor',0),((10.8,6.1),'bathroom',0)]
doors2=[((24.6,vB),1.0,'entrance'),((24.6,3.4),0.85,'room'),((24.6,vfl),0.85,'room'),((23.0,vbot),0.85,'room'),((23.7,4.5),0.8,'room'),((23.7,6.4),0.8,'room')]
labels2=[((25.0,-1.2),'living',2),((21.9,-4.3),'bedroom',2),((23.6,2.0),'kitchen',2),((22.6,4.5),'bathroom',2),((22.6,6.4),'storeroom',2),((24.6,6.0),'corridor',2)]
for pt,w,k in doors0: addd(mir(pt),w,k)
for pt,t,u in labels0: addl(mir(pt),t,1)
for pt,w,k in doors2: addd(mir(pt),w,k)
for pt,t,u in labels2: addl(mir(pt),t,3)
# corridor label
addl((18.9,9.35),'corridor',None)

# ---------- compute areas ----------
def band(path,t):
    return LineString(path).buffer(t/2,cap_style=2,join_style=2) if t>0 else LineString(path)
bands=unary_union([band(p,t) for p,t in W if t>0])
free=b.interior.difference(bands).difference(b.cores_union)
regs=b.regions(free)
def region_at(pt):
    p=Point(pt)
    for r in regs:
        if r.contains(p): return r
    return None
unit_net={0:0,1:0,2:0,3:0}
print('ROOM AREAS:')
for pt,t,u in labels:
    r=region_at(pt)
    a=r.area if r else 0
    print(f'  unit {u} {t:10s} {a:6.2f}  at {[round(v,2) for v in pt]}')
    if u is not None: unit_net[u]+=a
print('UNIT NET:',{k:round(v,2) for k,v in unit_net.items()})

# ---------- connectivity with doors open ----------
door_rects=[]
for pt,w,k in doors:
    # find wall orientation at pt: assume axis-aligned; door rect along wall
    # determine wall direction by checking nearby wall segments
    x,y=pt
    # try horizontal vs vertical: pick wall whose band contains pt
    horiz=False
    for path,t in W:
        if t==0: continue
        for i in range(len(path)-1):
            a=np.array(path[i]); c2=np.array(path[i+1])
            seg=LineString([a,c2])
            if seg.distance(Point(pt))<t/2+0.02:
                d=c2-a
                if abs(d[0])>abs(d[1]): horiz=True
    if horiz:
        door_rects.append(box(x-w/2,y-0.3,x+w/2,y+0.3))
    else:
        door_rects.append(box(x-0.3,y-w/2,x+0.3,y+w/2))
bands_open=unary_union([band(p,t) for p,t in W if t>0]).difference(unary_union(door_rects))
free_open=b.interior.difference(bands_open).difference(b.cores_union)
oregs=b.regions(free_open)
def oreg_at(pt):
    p=Point(pt)
    for r in oregs:
        if r.contains(p): return r
    return None
# corridor region
cor=oreg_at((18.9,9.35))
print('corridor area',round(cor.area,2),'touches stair', cor.distance(b.cores_uv[4])<0.05)
for u in range(4):
    ent=[pt for pt,w,k in doors if k=='entrance' and region_at(pt) is not None]
    # find entrance door for unit u by checking label unit nearby: use doors0/2 mapping
    pass
# check each unit's rooms share one open region
for u in range(4):
    pts=[pt for pt,t,uu in labels if uu==u]
    rs=set(id(oreg_at(pt)) for pt in pts)
    print('unit',u,'rooms in',len(rs),'open region(s)')

# ---------- export to xy ----------
def xy(p):
    v=b.itf(np.array(p)); return [round(float(v[0]),2),round(float(v[1]),2)]
out={'facade':0.3,
     'walls':[{'path':[xy(p) for p in path],'thickness':t} for path,t in W],
     'labels':[{'at':xy(pt),'type':t,**({'unit':u} if u is not None else {})} for pt,t,u in labels],
     'doors':[{'at':xy(pt),'width':w,'kind':k} for pt,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote layout.json: walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
