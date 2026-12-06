import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ux,uy=0.5497730395764558,0.8353140756355448
O=(10.12,0.0)
def G(p):  # local->global (reflection matrix, self-inverse)
    X,Y=p
    return (O[0]-uy*X+ux*Y, O[1]+ux*X+uy*Y)
def L(p):
    dx,dy=p[0]-O[0],p[1]-O[1]
    return (-uy*dx+ux*dy, ux*dx+uy*dy)
outline=Polygon(d['outline'])
F=0.3
inner=outline.buffer(-F,join_style=2)
clipper=outline.buffer(-0.12,join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
W=[]  # local walls: (pts, t)
def w(pts,t): W.append((pts,t))
# ---- structure
w([(4.5,5.835),(13,5.835)],0.25)      # stair A south
w([(4.5,5.835),(4.5,8.48)],0.25)       # landing A west
w([(-2,8.48),(13,8.48)],0.34)          # unit0|1 & stair A north
w([(-2,17.45),(13,17.45)],0.25)        # unit1|2
w([(5.0,28.16),(13,28.16)],0.42)       # unit2|stairB
w([(-2,28.3),(5.4,28.3)],0.45)         # unit2|landingB
w([(2.4,28.3),(2.4,30.89)],0.2)        # landing B west
w([(2.4,30.89),(13,30.89)],0.34)       # landing/stair B north
# ---- unit 0
w([(2.5,4.15),(2.5,8.48)],0.1)
w([(-2,4.15),(4.5,4.15)],0.1)
w([(-2,5.55),(2.5,5.55)],0.1)
w([(4.5,-2),(4.5,5.835)],0.1)
w([(8.09,-2),(8.09,3.0)],0.25)
w([(4.5,3.0),(8.09,3.0)],0)
# ---- unit 1
w([(4.35,8.48),(4.35,17.45)],0.12)
w([(-2,12.7),(4.35,12.7)],0.12)
w([(6.45,8.48),(6.45,13.9)],0.1)
w([(4.35,13.9),(6.45,13.9)],0.1)
w([(6.45,11.05),(9.05,11.05)],0.1)
w([(9.05,8.48),(9.05,11.05)],0.1)
w([(9.05,11.05),(13,11.05)],0)
LOG1=True
if LOG1:
    w([(8.8,14.9),(8.8,17.45)],0.15)
    w([(8.8,14.9),(13,14.9)],0.15)
# ---- unit 2
w([(3.3,17.45),(3.3,24.5)],0.12)
w([(-2,20.95),(3.3,20.95)],0.1)
w([(-2,24.5),(3.3,24.5)],0.12)
w([(2.4,24.5),(2.4,28.3)],0.12)
w([(3.3,19.85),(6.6,19.85)],0.1)
w([(4.65,17.45),(4.65,19.85)],0.1)
w([(6.6,17.45),(6.6,21.05)],0.12)
w([(4.65,21.05),(13,21.05)],0.12)
w([(4.65,21.05),(4.65,28.3)],0.1)
w([(4.65,25.45),(6.65,25.45)],0.1)
w([(6.65,25.45),(9.0,25.45)],0)
w([(9.0,25.45),(13,25.45)],0.15)
w([(9.0,25.45),(9.0,28.16)],0.15)
w([(6.65,25.45),(6.65,28.16)],0.1)
# ---- unit 3
w([(2.4,30.89),(2.4,32.3)],0.1)
w([(-2,32.3),(2.95,32.3)],0.1)
w([(2.95,32.3),(2.95,42)],0.12)
w([(-2,36.25),(2.95,36.25)],0.12)
w([(4.95,30.89),(4.95,37.4)],0.1)
w([(2.95,37.4),(4.95,37.4)],0.1)
w([(7.45,30.89),(7.45,34.05)],0.1)
w([(4.95,34.05),(7.45,34.05)],0.1)
w([(7.45,34.05),(13,34.05)],0)

labels=[
 ((1.5,2.0),'bedroom',0),((3.5,6.5),'corridor',0),((1.4,4.85),'storeroom',0),((1.4,7.0),'bathroom',0),
 ((6.2,1.5),'kitchen',0),((10,3),'living',0),
 ((5.5,7.1),'corridor',None),
 ((2,10.6),'bedroom',1),((2,15),'bedroom',1),((5.4,11),'corridor',1),((7.7,9.8),'bathroom',1),
 ((10.4,9.8),'kitchen',1),((7.5,14),'living',1),
 ((1.5,19.2),'bedroom',2),((1.5,22.7),'bedroom',2),((0.9,26.3),'bedroom',2),((8.7,19.3),'bedroom',2),
 ((3.95,23),'corridor',2),((3.95,18.7),'storeroom',2),((5.6,18.7),'bathroom',2),((5.6,26.7),'bathroom',2),
 ((7.8,26.7),'kitchen',2),((10,26.7),'balcony',2),((7.7,23.2),'living',2),
 ((4.0,29.6),'corridor',None),
 ((0.9,30.4),'bedroom',3),((1.2,34.3),'bedroom',3),((1.2,38.2),'bedroom',3),((3.9,34.5),'corridor',3),
 ((6.2,32.5),'bathroom',3),((9.2,32.5),'kitchen',3),((8,37),'living',3),
]
if LOG1: labels.append(((10.6,16.3),'balcony',1))
doors=[
 ((4.5,7.2),1.0,'entrance'),((3.5,4.15),0.8,'room'),((2.5,4.85),0.7,'room'),((2.5,6.4),0.8,'room'),((4.5,4.95),0.9,'room'),
 ((5.4,8.48),1.0,'entrance'),((4.35,9.6),0.8,'room'),((4.35,13.3),0.8,'room'),((6.45,10.0),0.8,'room'),((5.4,13.9),0.9,'room'),
 ((3.05,28.3),0.95,'entrance'),((3.3,20.4),0.8,'room'),((3.3,22.0),0.8,'room'),((2.4,25.5),0.8,'room'),((4.0,19.85),0.7,'room'),
 ((5.6,19.85),0.8,'room'),((6.6,20.45),0.8,'room'),((4.65,23.0),0.9,'room'),((4.65,26.8),0.8,'room'),((9.95,25.45),0.9,'room'),
 ((3.9,30.89),1.0,'entrance'),((2.4,31.7),0.8,'room'),((2.95,33.2),0.8,'room'),((2.95,36.9),0.8,'room'),((4.95,32.6),0.8,'room'),((4.95,35.5),0.9,'room'),
]
if LOG1: doors.append(((10.3,14.9),0.9,'room'))
r2=lambda p:[round(p[0],2),round(p[1],2)]
walls_out=[]
for pts,t in W:
    ls=LineString([G(p) for p in pts])
    c=ls.intersection(clipper)
    if c.geom_type!='LineString':
        c=max(c.geoms,key=lambda g:g.length)
    walls_out.append({"path":[r2(p) for p in c.coords],"thickness":t})
out={"facade":F,"walls":walls_out,
 "labels":[dict(at=r2(G(p)),type=ty,**({} if u is None else {"unit":u})) for p,ty,u in labels],
 "doors":[{"at":r2(G(p)),"width":wd,"kind":k} for p,wd,k in doors]}
json.dump(out,open('layout.json','w'))
