import json
from geo import *
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
P=Polygon(O); FAC=0.3
Pc=P.buffer(-0.15,join_style=2)  # facade centreline
cores=[Polygon(S1),Polygon(S2)]
M=41.92
T=0.12; D=0.25; C=0.26; X=0.3
# walls in local coords: (pts, thickness, extend_flags) ; points with v<=0 or >=14 or u<=0 get clipped to facade centreline
LO,HI=-1,15
def W(pts,t): return (pts,t)
west=[
 W([(10.99,LO),(10.99,HI)],C),           # A | landing/stair / B underlanding
 W([(13.83,3.9),(13.83,HI)],C),          # landing/stair | B
 W([(10.99,3.9),(13.83,3.9)],D),         # landing | B living
 # unit A
 W([(3.2,5.6),(10.99,5.6)],T),
 W([(LO,7.4),(10.99,7.4)],T),
 W([(3.2,LO),(3.2,4.5)],X),
 W([(LO,4.5),(3.2,4.5)],X),
 W([(3.2,4.5),(3.2,7.4)],T),
 W([(4.2,7.4),(4.2,HI)],T),
 W([(7.5,7.4),(7.5,HI)],T),
 W([(8.0,LO),(8.0,5.6)],0),
 # unit B
 W([(13.83,5.6),(18.2,5.6)],T),
 W([(13.83,7.4),(20.96,7.4)],T),
 W([(17.2,7.4),(17.2,HI)],T),
 W([(18.2,4.7),(18.2,7.4)],T),
 W([(18.2,4.7),(20.96,4.7)],T),
 W([(18.2,LO),(18.2,4.7)],0),
]
mid=[W([(20.96,LO),(20.96,HI)],D)]
def mir(p): return (round(M-p[0],3),p[1])
walls_l=west+mid+[([mir(p) for p in pts],t) for pts,t in west]
# labels west: (pt,type,unit)
lw_A=[((1.8,2.5),'balcony'),((5.5,3),'living'),((9.5,3),'kitchen'),((2,6),'bathroom'),((6,6.5),'corridor'),
      ((2.5,9.5),'bedroom'),((5.8,10),'bedroom'),((9.2,10),'bedroom')]
lw_B=[((15.5,3),'living'),((19.5,3),'kitchen'),((19.5,6.2),'bathroom'),((15.5,6.5),'corridor'),((15.5,10),'bedroom'),((19,10),'bedroom')]
labels_l=[(p,t,0) for p,t in lw_A]+[(p,t,2) for p,t in lw_B]+[(mir(p),t,1) for p,t in lw_A]+[(mir(p),t,3) for p,t in lw_B]
labels_l+=[((12.4,6.2),'corridor',None),((M-12.4,6.2),'corridor',None)]
dw=[((10.99,6.5),1.0,'entrance'),((13.83,6.5),1.0,'entrance'),
    ((5.5,5.6),0.9,'room'),((3.2,6.4),0.8,'room'),((3.7,7.4),0.8,'room'),((5.85,7.4),0.8,'room'),((9.0,7.4),0.8,'room'),((3.2,2.5),0.9,'room'),
    ((16.0,5.6),0.9,'room'),((18.2,6.5),0.8,'room'),((15.5,7.4),0.8,'room'),((17.7,7.4),0.8,'room')]
doors_l=dw+[(mir(p),w,k) for p,w,k in dw]

def clipw(pts):
    ls=LineString([to_w(p) for p in pts])
    r=ls.intersection(Pc)
    if r.geom_type=='LineString': return list(r.coords)
    # pick longest
    g=max(r.geoms,key=lambda g:g.length); return list(g.coords)
walls=[]
for pts,t in walls_l:
    c=clipw(pts); walls.append({"path":[[round(x,2),round(y,2)] for x,y in c],"thickness":t})
labels=[]
for p,t,u in labels_l:
    d={"at":list(to_w(p)),"type":t}
    if u is not None: d["unit"]=u
    labels.append(d)
doors=[{"at":list(to_w(p)),"width":w,"kind":k} for p,w,k in doors_l]
out={"facade":FAC,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
