import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
ang=math.atan2(45.29,26.66-11.59); th=ang-math.pi/2
c,s=math.cos(th),math.sin(th)
def inv(p): x,y=p; return [round(c*x-s*y,2), round(s*x+c*y,2)]
def fwd(p): x,y=p; return (c*x+s*y, -s*x+c*y)
W=[]
def w(pts,t): W.append((pts,t))
XW,XE,YS,YN=-1.07,10.85,3.79,51.24
P=0.12
# --- S1 block
w([(XW,10.68),(6.62,10.68)],0.2); w([(XW,13.41),(XE,13.41)],0.2); w([(6.62,10.68),(6.62,13.41)],0.22)
# unit0
w([(6.62,YS),(6.62,10.68)],P); w([(6.62,10.7),(XE,10.7)],0)
w([(3.0,9.2),(6.62,9.2)],P); w([(1.6,7.6),(1.6,10.68)],P); w([(XW,7.6),(3.0,7.6)],P); w([(3.0,YS),(3.0,9.2)],P)
# unit3 (y 13.41..23.25) and mirror unit4
def u3(m):
    f=(lambda y:y) if not m else (lambda y:46.5-y)
    L=[([(3.3,13.41),(3.3,21.45)],P),([(3.3,21.45),(4.7,21.45)],P),([(4.7,13.41),(4.7,23.25)],P),
       ([(XW,17.2),(3.3,17.2)],P),([(XW,20.25),(3.3,20.25)],P),([(6.62,13.41),(6.62,17.8)],P),
       ([(4.7,16.3),(6.62,16.3)],P),([(4.7,17.8),(6.62,17.8)],P),([(6.62,17.8),(XE,17.8)],0)]
    for pts,t in L: w([(x,f(y)) for x,y in pts],t)
u3(False); u3(True)
w([(XW,23.25),(XE,23.25)],0.25)
# S2 block
w([(XW,33.09),(XE,33.09)],0.2); w([(XW,35.80),(6.62,35.80)],0.2); w([(6.62,33.09),(6.62,35.80)],0.22)
# unit2
w([(6.62,35.80),(6.62,42.60)],P); w([(6.62,39.4),(XE,39.4)],0); w([(3.3,35.80),(3.3,40.9)],P); w([(3.3,40.9),(4.7,40.9)],P)
w([(XW,39.5),(3.3,39.5)],P); w([(4.7,37.3),(6.62,37.3)],P); w([(4.7,37.3),(4.7,42.60)],P); w([(4.7,39.8),(6.62,39.8)],P)
# S3 block
w([(XW,42.60),(XE,42.60)],0.2); w([(4.68,42.60),(4.68,45.29)],0.2); w([(XW,45.29),(4.68,45.29)],0.2)
# unit1
w([(4.68,45.29),(4.68,46.8)],P); w([(6.9,42.60),(6.9,46.8)],P); w([(3.2,46.8),(6.9,46.8)],P); w([(6.9,46.8),(XE,46.8)],0)
w([(3.2,45.29),(3.2,YN)],P)
labels=[]
def lab(x,y,t,u=None):
    l={"at":[x,y],"type":t}
    if u is not None: l["unit"]=u
    labels.append(l)
# unit0
lab(8.5,6,'living',0); lab(8.5,12,'kitchen',0); lab(4,9.9,'corridor',0); lab(0.3,9,'bathroom',0); lab(1,5.5,'bedroom',0); lab(4.8,6,'bedroom',0)
def u3l(m,u):
    f=(lambda y:y) if not m else (lambda y:46.5-y)
    for x,y,t in [(1,15.3,'bedroom'),(1,18.7,'bedroom'),(1,21.8,'bedroom'),(4,17,'corridor'),(5.6,14.8,'bathroom'),(5.6,17.05,'bathroom'),(8.5,15.5,'kitchen'),(8,20.5,'living')]:
        lab(x,f(y),t,u)
u3l(False,3); u3l(True,4)
for x,y,t in [(8.5,36.5,'living'),(8.5,41,'kitchen'),(1,37.6,'bedroom'),(1,41,'bedroom'),(4,39.5,'corridor'),(5.6,38.6,'bathroom'),(5.6,41.3,'storeroom')]: lab(x,y,t,2)
for x,y,t in [(1,48,'bedroom'),(3.9,46,'corridor'),(5.8,44.5,'bathroom'),(8.8,44.5,'kitchen'),(7,49,'living')]: lab(x,y,t,1)
doors=[]
def dr(x,y,wd,k='room'): doors.append({"at":[x,y],"width":wd,"kind":k})
# unit0
dr(2.6,10.68,1.0,'entrance'); dr(1.6,8.6,0.85); dr(2.3,7.6,0.85); dr(4.5,9.2,0.85); dr(6.62,9.9,0.9)
def u3d(m):
    f=(lambda y:y) if not m else (lambda y:46.5-y)
    dr(3.9,f(13.41),1.0,'entrance'); dr(3.3,f(15.0),0.85); dr(3.3,f(18.6),0.85); dr(4.0,f(21.45),0.85)
    dr(4.7,f(14.9),0.85); dr(4.7,f(17.05),0.85); dr(4.7,f(19.2),0.9)
u3d(False); u3d(True)
dr(3.9,35.80,1.0,'entrance'); dr(3.3,38.4,0.85); dr(4.0,40.9,0.85); dr(4.7,38.6,0.85); dr(4.7,40.4,0.85); dr(6.62,36.6,0.9)
dr(3.9,45.29,1.0,'entrance'); dr(3.2,46.05,0.85); dr(4.68,46.05,0.85); dr(3.94,46.8,0.9)
out={"facade":0.3,
 "walls":[{"path":[inv(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[{**l,"at":inv(l["at"])} for l in labels],
 "doors":[{**dd,"at":inv(dd["at"])} for dd in doors]}
open('layout.json','w').write(json.dumps(out))
# local check
OL=Polygon([fwd(p) for p in O])
band=OL.difference(OL.buffer(-0.3,join_style=2))
cores=[Polygon([fwd(p) for p in k['polygon']]) for k in d['cores']]
wl=unary_union([LineString(p).buffer(max(t,0.001)/2,cap_style=2,join_style=2) for p,t in W])
free=OL.difference(band).difference(wl).difference(unary_union(cores))
tot={}
for g in getattr(free,'geoms',[free]):
    ls=[l for l in labels if g.contains(Point(l['at']))]
    if not ls: print('UNLAB',round(g.area,2),[round(v,1) for v in g.bounds]); continue
    l=ls[0]; print(l.get('unit'),l['type'],round(g.area,2),len(ls))
    if l.get('unit') is not None: tot[l['unit']]=tot.get(l['unit'],0)+g.area
print({k:round(v,1) for k,v in tot.items()})
