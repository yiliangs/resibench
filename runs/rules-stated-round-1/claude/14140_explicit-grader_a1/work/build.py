import json, math
from tf import fwd, inv
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('in.json'))
OL=Polygon([fwd(p) for p in d['outline']])
OUT='OUT'
def extend(p, q):
    # extend from p in direction toward q's beyond q until outline, end 0.1 inside
    dx,dy=q[0]-p[0],q[1]-p[1]; L=math.hypot(dx,dy); dx/=L; dy/=L
    ray=LineString([q,(q[0]+dx*30,q[1]+dy*30)])
    inter=ray.intersection(OL.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    best=min(pts,key=lambda r: Point(q).distance(r))
    return (best.x-dx*0.1,best.y-dy*0.1)
W=[]
def wall(pts,t,ends=(False,False)):
    pts=[tuple(p) for p in pts]
    if ends[0]: pts[0]=extend(pts[1],(pts[0][0]-(pts[1][0]-pts[0][0])*1e-3,pts[0][1]-(pts[1][1]-pts[0][1])*1e-3)) if False else extend(pts[1],pts[0])
    if ends[1]: pts[-1]=extend(pts[-2],pts[-1])
    W.append((pts,t))
N=(False,True); S=(False,True)
# --- global walls ---
# unit0 / S1, L1 west
wall([(11.42,-3.7),(11.42,3.0)],0.2,(False,True))
# S1 east + shaft2
wall([(14.07,-3.7),(14.07,3.0)],0.4,(False,True))
# unit0/unit1 below L1
wall([(14.07,-3.7),(14.07,-7.0)],0.2,(False,True))
# long wall v=-3.7 from west outline to 20.5
wall([(8.0,-3.7),(20.5,-3.7)],0.15,(True,False))
# unit1/unit2 party wall incl shaft5
wall([(23.0,-1.0),(23.0,2.0)],0.25,(False,True))
wall([(23.0,-1.0),(23.0,-8.0)],0.25,(False,True))
# S2 west + shaft4
wall([(33.71,-3.2),(33.71,2.0)],0.45,(False,True))
# shaft7 wall
wall([(33.86,-3.06),(33.86,-6.3)],0.45)
wall([(33.86,-6.3),(33.86,-8.0)],0.2,(False,True))
# L2 south
wall([(33.86,-6.3),(36.46,-6.3)],0.15)
# S2 east + shaft6
wall([(36.46,-6.3),(36.46,2.0)],0.38,(False,True))
# --- unit 0 ---
wall([(8.0,-0.38),(11.42,-0.38)],0.3,(True,False))
wall([(9.3,-0.38),(9.3,2.0)],0.12,(False,True))
wall([(8.3,-0.38),(8.3,-3.7)],0.12)
# --- unit 1 ---
wall([(14.07,-0.2),(23.0,-0.2)],0.15)
wall([(18.2,-0.2),(18.2,2.0)],0.12,(False,True))
wall([(17.5,-1.6),(17.5,-3.7)],0.12)
wall([(17.5,-1.6),(20.5,-1.6)],0.12)
wall([(20.5,-0.2),(20.5,-3.7)],0.12)
wall([(20.5,-3.7),(23.0,-3.7)],0.0)
wall([(23.0,-6.3),(20.5,-6.3),(20.5,-8.0)],0.2,(False,True))
# --- unit 2 ---
wall([(23.0,-1.2),(33.71,-1.2)],0.15)
wall([(26.6,-1.2),(26.6,1.0)],0.12,(False,True))
wall([(30.05,-1.2),(30.05,1.0)],0.12,(False,True))
wall([(23.0,-2.7),(31.84,-2.7)],0.12)
wall([(31.84,-2.7),(31.84,-6.3),(33.86,-6.3)],0.12)
wall([(25.6,-2.7),(25.6,-4.6)],0.12)
wall([(27.43,-2.7),(27.43,-4.6)],0.12)
wall([(23.0,-4.6),(27.43,-4.6)],0.12)
wall([(27.43,-4.6),(31.84,-4.6)],0.0)
wall([(26.6,-4.6),(26.6,-8.0)],0.12,(False,True))
# --- unit 3 ---
wall([(36.46,-1.2),(44.0,-1.2)],0.15,(False,True))
wall([(40.6,-1.2),(40.6,1.0)],0.12,(False,True))
wall([(42.4,-1.2),(42.4,1.0)],0.12,(False,True))
wall([(40.0,-2.7),(44.0,-2.7)],0.12,(False,True))
wall([(40.0,-2.7),(40.0,-5.2)],0.12)
wall([(43.23,-2.7),(43.23,-5.2)],0.12)
wall([(36.46,-5.2),(40.0,-5.2)],0.12)
wall([(40.0,-5.2),(43.23,-5.2)],0.0)
wall([(43.23,-5.2),(44.0,-5.2)],0.12,(False,True))
wall([(38.47,-5.2),(38.47,-8.0)],0.12,(False,True))

L=[]
def lab(p,t,u=None):
    L.append((p,t,u))
lab((9.5,-6),'living',0); lab((7.5,1.5),'bedroom',0); lab((10.3,1.5),'bathroom',0)
lab((7.0,-2),'kitchen',0); lab((9.8,-2),'corridor',0)
lab((12.7,-2.9),'corridor'); lab((35.2,-4.6),'corridor')
lab((16,1.5),'bedroom',1); lab((20.5,1.5),'bedroom',1); lab((15.8,-2),'corridor',1)
lab((19,-2.6),'bathroom',1); lab((21.7,-2),'kitchen',1); lab((17,-6),'living',1); lab((21.7,-7.4),'balcony',1)
lab((24.8,0.6),'bedroom',2); lab((28.3,0.6),'bedroom',2); lab((31.8,0.6),'bedroom',2)
lab((28,-2),'corridor',2); lab((24.3,-3.6),'bathroom',2); lab((26.5,-3.6),'bathroom',2)
lab((29.6,-3.6),'kitchen',2); lab((24.8,-6.8),'bedroom',2); lab((29,-7),'living',2)
lab((38.5,0.6),'bedroom',3); lab((41.5,0.6),'bathroom',3); lab((44,0.6),'bedroom',3)
lab((38,-3.5),'corridor',3); lab((41.6,-3.9),'kitchen',3); lab((44.4,-3.9),'bathroom',3)
lab((42,-7.2),'living',3); lab((36,-7.7),'bedroom',3)
D=[]
def door(p,w,k='room'): D.append((p,w,k))
door((11.42,-2.87),1.0,'entrance'); door((14.07,-2.7),1.0,'entrance')
door((33.86,-5.6),1.0,'entrance'); door((36.46,-4.4),1.0,'entrance')
# u0
door((8.8,-0.38),0.8); door((10.4,-0.38),0.8); door((8.3,-2.0),0.8); door((9.8,-3.7),0.9)
# u1
door((15.6,-0.2),0.8); door((19.6,-0.2),0.8); door((19.0,-1.6),0.8); door((15.8,-3.7),0.9); door((21.7,-6.3),0.9)
# u2
door((24.6,-1.2),0.8); door((28.3,-1.2),0.8); door((32.6,-1.2),0.8)
door((24.4,-2.7),0.8); door((26.5,-2.7),0.8); door((31.84,-5.4),0.9); door((26.6,-5.6),0.8)
# u3
door((38.6,-1.2),0.8); door((41.5,-1.2),0.8); door((44.0,-1.2),0.8)
door((44.4,-2.7),0.8); door((39.3,-5.2),0.9); door((37.5,-5.2),0.8)

r=lambda p:[round(c,2) for c in inv(p)]
out={"facade":0.3,
 "walls":[{"path":[r(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict({"at":r(p),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":r(p),"width":w,"kind":k} for p,w,k in D]}
json.dump(out,open('layout.json','w'))
# self check
inner=OL.buffer(-0.3,join_style=2)
wb=unary_union([LineString(pts).buffer(t/2,cap_style=2,join_style=2) for pts,t in W if t>0])
cores=unary_union([Polygon([fwd(p) for p in c['polygon']]) for c in d['cores']])
free=inner.difference(wb).difference(cores)
# zero walls split
from shapely.ops import split
for pts,t in W:
    if t==0: free=free.difference(LineString(pts).buffer(0.001))
faces=list(free.geoms)
tot={}
for p,t,u in L:
    f=[g for g in faces if g.contains(Point(p))]
    if not f: print('LABEL NOT IN FACE',p,t,u); continue
    a=f[0].area; tot[u]=tot.get(u,0)+(a if t!='balcony' else 0)
    mr=f[0].minimum_rotated_rectangle; xs=mr.exterior.coords
    s=sorted([math.dist(xs[0],xs[1]),math.dist(xs[1],xs[2])])
    print(u,t,round(a,1),'rect',round(s[0],2),round(s[1],2))
print(tot)
used=sum(g.area for g in faces if any(g.contains(Point(p)) for p,_,_ in L))
print('unlabeled faces',[round(g.area,2) for g in faces if not any(g.contains(Point(p)) for p,_,_ in L)])
