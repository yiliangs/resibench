import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
D=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
A=math.radians(35.0); c,s=math.cos(A),math.sin(A)
def g(p): u,v=p; return (u*c-v*s, u*s+v*c)
def l(p): x,y=p; return (x*c+y*s, -x*s+y*c)
OUT=Polygon(D['outline'])
F=0.3
INNER=OUT.buffer(-F,join_style=2)
def ext(p,q):
    # extend from q beyond p direction p->q... returns point at facade centre beyond q along p->q
    pu,pv=p; qu,qv=q; L=math.hypot(qu-pu,qv-pv); du,dv=(qu-pu)/L,(qv-pv)/L
    # march
    t=0
    while True:
        pt=(qu+du*t,qv+dv*t)
        if not INNER.contains(Point(g(pt))): break
        t+=0.01
    return (qu+du*(t+0.13),qv+dv*(t+0.13))
W=[];LB=[];DR=[]
def wall(pts,t,f0=False,f1=False):
    pts=list(pts)
    if f0: pts[0]=ext(pts[1],pts[0])
    if f1: pts[-1]=ext(pts[-2],pts[-1])
    W.append((pts,t))
def lab(at,typ,unit=None): LB.append((at,typ,unit))
def door(at,w,kind='room'): DR.append((at,w,kind))
N=16.0; S=-8.0; E=35.6; Wst=11.5  # nominal, extended to facade
# ---- public / demising
wall([(17.05,-2.6),(17.05,6.15)],0.25)
wall([(17.05,-2.6),(23.42,-2.6)],0.25)
wall([(23.42,S),(23.42,4.2)],0.24,f0=True)
wall([(Wst,6.15),(23.6,6.15)],0.25,f0=True)
lab((17.9,2.0),'corridor')
door((23.42,-1.25),1.0,'entrance'); door((17.05,1.0),1.0,'entrance'); door((17.85,6.15),1.0,'entrance')
# ---- U0 east
wall([(23.42,-0.45),(E,-0.45)],0.12,f1=True)
for u in (26.55,29.55,32.55): wall([(u,-0.45),(u,4.0)],0.12,f1=True)
wall([(23.42,-2.05),(E,-2.05)],0.12,f1=True)
wall([(28.4,-2.05),(29.15,-2.05)],0.32)
wall([(23.42,-4.6),(28.77,-4.6)],0.12)
wall([(26.15,-2.05),(26.15,-4.6)],0.12)
wall([(28.77,-2.05),(28.77,-4.6)],0.12)
wall([(28.77,-4.6),(32.05,-4.6)],0.0)
wall([(28.77,-4.6),(28.77,S)],0.0,f1=True)
wall([(32.05,-2.05),(32.05,-4.6),(E,-4.6)],0.15,f1=True)
for i,u in enumerate((25.0,28.0,31.0,34.0)):
    lab((u,1.8),'bedroom',0); door((u+(0.3 if i==0 else 0),-0.45),0.85)
lab((29,-1.25),'corridor',0)
lab((24.8,-3.3),'bathroom',0); lab((27.4,-3.3),'bathroom',0)
door((24.8,-2.05),0.8); door((27.4,-2.05),0.8)
lab((30.4,-3.3),'kitchen',0); door((30.5,-2.05),0.9)
lab((33.8,-3.3),'balcony',0); door((33.8,-4.6),0.9)
lab((26,-6.2),'dining',0); lab((32,-6.2),'living',0)
# ---- U2 southwest
wall([(15.5,-2.6),(15.5,6.15)],0.12)
wall([(Wst,-2.6),(15.5,-2.6)],0.12,f0=True)
wall([(15.5,-2.6),(17.05,-2.6)],0.0)
wall([(Wst,0.85),(15.5,0.85)],0.12,f0=True)
wall([(Wst,3.05),(15.5,3.05)],0.12,f0=True)
wall([(15.5,4.3),(17.05,4.3)],0.1)
wall([(11.6,1.5),(11.6,2.48)],0.4)
wall([(16.0,S),(16.0,-4.25),(Wst,-4.25)],0.15,f0=True,f1=True)
wall([(17.05,-2.6),(17.05,-4.9),(21.0,-4.9),(21.0,-2.6)],0.0)
lab((16.2,0.0),'corridor',2); lab((16.2,5.2),'storeroom',2)
lab((13.5,-1.0),'bedroom',2); lab((13.5,2.0),'bathroom',2); lab((13.5,4.5),'bedroom',2)
lab((19,-3.8),'kitchen',2); lab((18,-6.2),'living',2); lab((13.4,-6.0),'balcony',2)
door((15.5,-1.0),0.85); door((15.5,2.0),0.8); door((15.5,3.7),0.8); door((16.24,4.3),0.7); door((13.4,-4.25),0.9)
# ---- U1 north
wall([(17.05,6.15),(17.05,N)],0.12,f1=True)
wall([(18.6,6.15),(18.6,10.35)],0.12)
wall([(18.6,10.35),(25.2,10.35)],0.12,f1=True)
wall([(17.05,11.85),(25.2,11.85)],0.12,f1=True)
wall([(23.0,10.35),(23.0,11.85)],0.1)
wall([(21.0,11.85),(21.0,N)],0.12,f1=True)
wall([(18.6,8.2),(21.25,8.2)],0.1)
wall([(21.25,6.15),(21.25,10.35)],0.12)
wall([(Wst,11.85),(15.95,11.85),(15.95,N)],0.15,f0=True,f1=True)
wall([(14.5,6.15),(14.5,9.0),(17.05,9.0)],0.0)
lab((17.8,8.5),'corridor',1); lab((24,11.1),'storeroom',1)
lab((19,14),'bedroom',1); lab((23,14),'bedroom',1); lab((23,8.3),'bedroom',1)
lab((19.9,9.3),'bathroom',1); lab((19.9,7.2),'bathroom',1)
lab((15.8,7.5),'kitchen',1); lab((13.5,9.5),'living',1); lab((13.5,14),'balcony',1)
door((17.05,9.7),0.9); door((18.6,7.2),0.8); door((19.9,10.35),0.8); door((22.2,10.35),0.85)
door((23.0,11.1),0.7); door((19.0,11.85),0.85); door((22.5,11.85),0.85); door((14.0,11.85),0.9)

R=lambda p:[round(p[0],2),round(p[1],2)]
outj={"facade":F,"walls":[{"path":[R(g(p)) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict(at=R(g(a)),type=ty,**({} if un is None else {"unit":un})) for a,ty,un in LB],
 "doors":[{"at":R(g(a)),"width":w,"kind":k} for a,w,k in DR]}
json.dump(outj,open('layout.json','w'))
