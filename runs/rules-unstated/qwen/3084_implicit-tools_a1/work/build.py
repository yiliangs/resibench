import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from collections import defaultdict

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
p0 = np.array([0.0,12.52]); p1 = np.array([17.12,19.78])
d = p1-p0; d/=np.linalg.norm(d); n = np.array([-d[1],d[0]])
origin = np.array([4.79,0.0]); R = np.array([d,n])
def to_local(pts): return (np.array(pts)-origin)@R.T
def to_world(pts): return np.array(pts)@R + origin
Loutline = Polygon(to_local(data['outline']))
Lcores = [Polygon(to_local(c['polygon'])) for c in data['cores']]

FAC=0.3
ub=[0.0,3.95,7.79,11.63,15.47,19.21]
DN=10.8
X5=6.7   # unit5 north wall / public strip south
walls=[];labels=[];doors=[]
def W(p,t):walls.append((p,t))
def L(a,ty,u=None):labels.append((a,ty,u))
def D(a,w,k):doors.append((a,w,k))

W([[-0.1,DN],[19.22,DN]],0.15)
for u in ub[1:-1]: W([[u,-0.1],[u,DN]],0.15)
W([[19.21,-0.1],[19.21,DN]],0.15)          # unit4 east
W([[21.58,-0.1],[21.58,X5]],0.15)          # regionB / unit5 west (up to unit5 north wall)
W([[21.58,X5],[26.72,X5]],0.15)            # unit5 north / public strip south

bath_side=['W','E','W','E','W']
for k in range(5):
    Wst,E=ub[k],ub[k+1]
    W([[Wst,7.5],[E,7.5]],0.12)
    W([[Wst,5.5],[E,5.5]],0.0)
    bw=2.14
    if bath_side[k]=='W':
        bx0,bx1=Wst,Wst+bw; inner=bx1; hall_u=(bx1+E)/2
    else:
        bx0,bx1=E-bw,E; inner=bx0; hall_u=(Wst+bx0)/2
    W([[inner,7.5],[inner,9.5]],0.12)
    W([[bx0,9.5],[bx1,9.5]],0.12)
    L([(Wst+E)/2,2.8],'living',k)
    L([(Wst+E)/2,6.5],'kitchen',k)
    L([(bx0+bx1)/2,8.5],'bathroom',k)
    L([hall_u,9.9],'corridor',k)
    D([hall_u,DN],0.9,'entrance')
    D([hall_u,7.5],0.8,'room')
    D([inner,8.5],0.75,'room')

# unit5 wing interior
W([[21.58,-2.1],[26.72,-2.1]],0.12)        # bedroom south / living north
W([[23.5,1.2],[23.5,4.3]],0.12)            # bath east wall
W([[21.58,4.3],[23.5,4.3]],0.12)           # bath north / hall south
W([[21.58,1.2],[23.5,1.2]],0.12)           # bath south / kitchen north
W([[23.5,-2.1],[23.5,1.2]],0.0)            # kitchen open to living
L([24.0,-3.6],'bedroom',5)
L([25.1,1.0],'living',5)
L([22.6,-0.5],'kitchen',5)
L([22.6,2.9],'bathroom',5)
L([24.5,5.5],'corridor',5)
L([20.4,2.2],'storeroom',5)
D([24.0,X5],0.9,'entrance')                # public strip -> hall
D([25.1,-2.1],0.8,'room')                  # living -> bedroom
D([22.6,4.3],0.75,'room')                  # hall -> bath
D([21.58,0.7],0.8,'room')                  # kitchen -> storeroom
W([[23.5,4.3],[26.72,4.3]],0.0)            # hall/living open east

# public labels
L([9.0,11.4],'corridor')
L([20.4,5.6],'corridor')        # regionB north landing
L([24.3,7.0],'corridor')        # wing public strip
L([20.0,13.5],'corridor')       # lift lobby

for i in [0,1,3,4,6,7,8]:
    W(list(Lcores[i].exterior.coords),0.1)

def band(p,t):
    ls=LineString(p)
    return ls.buffer(0.0001) if t==0 else ls.buffer(t/2,cap_style=2,join_style=2)
facband=Loutline.difference(Loutline.buffer(-FAC))
wallband=unary_union([band(p,t) for p,t in walls])
solid=unary_union([facband,wallband,unary_union(Lcores)])
free=Loutline.difference(solid)
cells=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
unit_area=defaultdict(float); unused=0; rc=defaultdict(list); un=[]
for c in cells:
    lab=None
    for a,ty,u in labels:
        if c.contains(Point(a)): lab=(ty,u);break
    if lab is None:
        unused+=c.area; un.append((round(c.area,2),tuple(round(x,2) for x in c.centroid.coords[0])))
    else:
        rc[lab[1]].append((lab[0],round(c.area,2)))
        if lab[1] is not None: unit_area[lab[1]]+=c.area
print('cells',len(cells))
print('net',{k:round(unit_area[k],2) for k in range(6)},'target',[37]*5+[63])
print('unused %.2f (%.2f%%) coverage %.4f'%(unused,100*unused/Loutline.area,1-unused/Loutline.area))
for u in un: print('  UNUSED',u)
for k in range(6): print('unit',k,rc[k])
print('public',rc[None])

# ---- connectivity checks ----
def cell_of(pt):
    for i,c in enumerate(cells):
        if c.contains(Point(pt)) or c.distance(Point(pt))<1e-6: return i
    return None
celllab={}
for i,c in enumerate(cells):
    for a,ty,u in labels:
        if c.contains(Point(a)): celllab[i]=(ty,u);break
parent=list(range(len(cells)))
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]];x=parent[x]
    return x
def union(a,b):
    if a is None or b is None: return
    ra,rb=find(a),find(b)
    if ra!=rb: parent[ra]=rb
# zero-thickness openings
for p,t in walls:
    if t==0:
        ls=LineString(p); Llen=ls.length
        for s in np.arange(0.1,Llen,0.3):
            pt=ls.interpolate(s); 
            # perpendicular
            pt2=ls.interpolate(min(s+0.05,Llen)); pt0=ls.interpolate(max(s-0.05,0))
            dx,dy=pt2.x-pt0.x,pt2.y-pt0.y; nn=np.hypot(dx,dy)
            if nn==0: continue
            px,py=-dy/nn,dx/nn
            union(cell_of((pt.x+px*0.06,pt.y+py*0.06)),cell_of((pt.x-px*0.06,pt.y-py*0.06)))
# doors
def nearest_wall_dir(p):
    best=None;bd=1e9
    for path,t in walls:
        if t==0: continue
        ls=LineString(path)
        d=ls.distance(Point(p))
        if d<bd: bd=d;best=(ls,p)
    ls,_=best
    s=ls.project(Point(p)); pt2=ls.interpolate(min(s+0.05,ls.length)); pt0=ls.interpolate(max(s-0.05,0))
    dx,dy=pt2.x-pt0.x,pt2.y-pt0.y; nn=np.hypot(dx,dy)
    return (-dy/nn,dx/nn),bd
door_report=[]
for a,w,k in doors:
    (px,py),bd=nearest_wall_dir(a)
    c1=cell_of((a[0]+px*0.3,a[1]+py*0.3)); c2=cell_of((a[0]-px*0.3,a[1]-py*0.3))
    union(c1,c2)
    l1=celllab.get(c1);l2=celllab.get(c2)
    door_report.append((k,tuple(a),l1,l2,round(bd,3)))
print('--- doors ---')
for dr in door_report: print(dr)
# unit connectivity
for k in range(6):
    ids=[i for i,l in celllab.items() if l[1]==k]
    roots={find(i) for i in ids}
    print('unit',k,'cells',len(ids),'connected' if len(roots)==1 else 'DISCONNECTED %s'%roots)
pub=[i for i,l in celllab.items() if l[1] is None]
stair=Lcores[2]
touch=[i for i in pub if cells[i].distance(stair)<0.06]
for i in touch[1:]: union(touch[0],i)
print('public roots',{find(i) for i in pub})
for i in pub:
    print('public cell',i,'area %.2f'%cells[i].area,'touches stair' if cells[i].distance(stair)<0.06 else 'NOT touching stair', tuple(round(x,2) for x in cells[i].centroid.coords[0]))
# entrance check
for k,tuple_a,l1,l2,bd in door_report:
    if k=='entrance':
        ok=(l1 and l2 and ((l1[1] is None)!=(l2[1] is None)))
        print('entrance',tuple_a,'OK' if ok else 'BAD',l1,l2)
# daylight check
print('--- daylight ---')
for i,c in enumerate(cells):
    l=celllab.get(i)
    if l and l[0] in ('living','bedroom','kitchen'):
        d=c.distance(Loutline.boundary)
        print(l,'area %.2f'%c.area,'facade dist %.2f'%d,'OK' if d<FAC+0.05 else 'NO WINDOW')

# ---- emit JSON (world coords) ----
def rw(pts): return [[round(float(x),2),round(float(y),2)] for x,y in to_world(pts)]
out={'facade':FAC,
 'walls':[{'path':rw(p),'thickness':t} for p,t in walls],
 'labels':[{'at':rw([a])[0],'type':ty,**({'unit':u} if u is not None else {})} for a,ty,u in labels],
 'doors':[{'at':rw([a])[0],'width':w,'kind':k} for a,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote layout.json')
