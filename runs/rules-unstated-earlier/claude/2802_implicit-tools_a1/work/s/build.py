import json,math
exec(open('/home/agent/work/inp.py').read())
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
th=math.atan2(1.1,6.68); c,s=math.cos(th),math.sin(th)
def toL(p): x,y=p; return (c*x-s*y, s*x+c*y)
def toG(p): x,y=p; return (round(c*x+s*y,2), round(-s*x+c*y,2))
F=0.35
YW=2.45  # wall end inside south facade band
walls=[];labels=[];doors=[]
def W(pts,t): walls.append((pts,t))
def Lb(p,ty,u=None): labels.append((p,ty,u))
def Dr(p,w,k='room'): doors.append((p,w,k))
# ---- unit A template (local) ----
SW=12.03; ST=0.22   # stair/landing wall
HX0=7.7; HX1=9.4; HB=4.7; BX=5.3
tA_w=[]; tA_l=[]; tA_d=[]
def w(pts,t): tA_w.append((pts,t))
def l(p,ty): tA_l.append((p,ty))
def d(p,wd,k='room'): tA_d.append((p,wd,k))
w([(HX1,YW),(HX1,SW)],0.2)        # hall/bedroom column wall
w([(HX1,8.7),(13.6,8.7)],0.12)
w([(HX1,5.6),(13.6,5.6)],0.12)
w([(HX0,HB),(HX0,SW)],0.15)        # hall west wall
w([(BX,11.4),(BX,SW)],0.15)
w([(HX0,HB),(HX1,HB)],0)           # hall/kitchen open
w([(5.2,HB),(HX0,HB)],0)           # kitchen/living
w([(5.2,YW),(5.2,HB)],0)
BX=5.3
w([(BX,6.6),(BX,SW)],0.12)
w([(BX,6.6),(HX0,6.6)],0.12)
w([(BX,7.7),(HX0,7.7)],0.12)
w([(BX,9.6),(HX0,9.6)],0.1)
l((11.4,10.4),'bedroom'); l((11.4,7.1),'bedroom'); l((11.4,4.1),'bedroom')
l((8.55,8.0),'corridor'); l((7.2,3.7),'kitchen'); l((3.0,7.0),'living')
l((6.5,10.8),'bathroom'); l((6.5,8.65),'bathroom'); l((6.5,7.15),'storeroom')
d((8.5,SW),1.0,'entrance')
d((HX1,10.3),0.8); d((HX1,7.15),0.8); d((HX1,5.1),0.8)
d((HX0,10.8),0.8); d((HX0,8.65),0.8); d((HX0,7.15),0.8); d((HX0,5.6),0.9)
def inst(fy,u):
    for pts,t in tA_w: W([(x,fy(y)) for x,y in pts],t)
    for (x,y),ty in tA_l: Lb((x,fy(y)),ty,u)
    for (x,y),wd,k in tA_d: Dr((x,fy(y)),wd,k)
inst(lambda y:y,0)
inst(lambda y:26.82-y,1)
inst(lambda y:21.88+y,2)
inst(lambda y:48.7-y,3)
# demising B/C
W([(0.75,24.35),(13.6,24.35)],0.28)
# landings: walls already from template (y=SW mirrored) but only x>=? extend to west facade
for y in (SW,26.82-SW,21.88+SW,48.7-SW):
    yy=11.4 if y<13 else (26.82-11.4 if y<20 else (21.88+11.4 if y<35.29 else 48.7-11.4))
    W([(0.75,yy),(BX,yy)],ST)
    W([(BX,y),(HX0,y)],ST)
    W([(HX0,y),(14.4,y)],ST)
Lb((3.0,13.41),'corridor'); Lb((3.0,35.29),'corridor')
# shaft rings
cores=[]
for co in D['cores']:
    P=Polygon(co['polygon']); cores.append((co['type'],P))
    if co['type']=='shaft':
        Lp=Polygon([toL(p) for p in co['polygon']])
        x0,y0,x1,y1=Lp.bounds; o=0.07
        W([(x0-o,y0-o),(x1+o,y0-o),(x1+o,y1+o),(x0-o,y1+o),(x0-o,y0-o)],0.1)
out={"facade":F,
 "walls":[{"path":[list(toG(p)) for p in pts],"thickness":t} for pts,t in walls],
 "labels":[dict({"at":list(toG(p)),"type":ty},**({"unit":u} if u is not None else {})) for p,ty,u in labels],
 "doors":[{"at":list(toG(p)),"width":wd,"kind":k} for p,wd,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
