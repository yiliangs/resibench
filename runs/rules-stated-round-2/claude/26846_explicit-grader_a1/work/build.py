import math, json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
exec(open('frame.py').read().split("a=math")[0])
a=math.atan2(-5.7,-7.44)+math.pi; c,s=math.cos(a),math.sin(a); ox,oy=13.89,0.0
def G(p): X,Y=p; return [round(ox+X*c-Y*s,2), round(oy+X*s+Y*c,2)]
F=0.45
T=0.12
W=[]  # local walls
def w(pts,t=T): W.append((pts,t))
# bottom unit
w([(3.55,0.2),(3.55,10.28)])
w([(3.55,10.28),(3.55,13.07)],0.15)
w([(3.55,4.9),(10.3,4.9)])
w([(-0.5,5.92),(3.55,5.92)])
w([(-1.5,9.1),(3.55,9.1)])
w([(4.92,4.9),(4.92,10.28)])
w([(6.77,4.9),(6.77,10.28)])
w([(4.92,7.0),(6.77,7.0)])
w([(3.55,10.28),(11.5,10.28)],0.24)
w([(-1.3,13.07),(11.5,13.07)],0.24)
# top unit
w([(3.55,13.07),(3.55,15.93)])
w([(4.92,13.07),(4.92,15.93)])
w([(2.8,15.93),(3.55,15.93)])
w([(4.92,15.93),(6.95,15.93)])
w([(6.95,13.07),(6.95,17.29)])
w([(2.8,15.93),(2.8,17.29)])
w([(-1.5,17.3),(10.3,17.3)],0.14)
w([(3.8,17.29),(3.8,21.7)])
L=[]
def lab(p,t,u=None): L.append((p,t,u))
lab((1.9,2.5),'bedroom',1); lab((6.5,2.5),'living',1); lab((1.0,7.5),'bedroom',1); lab((1.0,11.0),'bedroom',1)
lab((4.2,7.5),'corridor',1); lab((5.8,6.0),'bathroom',1); lab((5.8,8.6),'bathroom',1); lab((8.5,7.5),'kitchen',1)
lab((6.0,11.6),'corridor')
lab((0.8,15.0),'bedroom',0); lab((4.2,14.5),'corridor',0); lab((5.9,14.5),'bathroom',0); lab((8.5,15.0),'kitchen',0)
lab((1.8,19.4),'bedroom',0); lab((7.0,19.4),'living',0)
D=[]
def door(p,wd,k='room'): D.append((p,wd,k))
door((4.24,10.28),1.0,'entrance'); door((4.24,13.07),1.0,'entrance')
door((3.55,5.42),0.85); door((3.55,7.5),0.85); door((3.55,9.6),0.85); door((4.24,4.9),0.9)
door((4.92,6.0),0.85); door((4.92,8.6),0.85); door((8.4,4.9),0.9)
door((3.55,14.5),0.85); door((4.92,14.6),0.85); door((2.8,16.61),0.85); door((3.30,17.3),0.85); door((5.6,17.3),0.9); door((6.95,16.61),0.85); door((8.5,17.3),0.9)
out={"facade":F,"walls":[{"path":[G(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict({"at":G(p),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":G(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
# simulate
P=Polygon(O); inner=P.buffer(-F,join_style=2).difference(Polygon(C))
wl=unary_union([LineString([G(p) for p in pts]).buffer(t/2,cap_style=2,join_style=2) for pts,t in W])
rooms=inner.difference(wl)
geoms=list(rooms.geoms)
tot={}
for p,t,u in L:
    pt=Point(G(p)); g=[g for g in geoms if g.contains(pt)]
    ar=g[0].area if g else None
    r=g[0].minimum_rotated_rectangle if g else None
    print(t,u,round(ar,2) if ar else None)
    tot[u]=tot.get(u,0)+(ar or 0)
print(tot)
print('unclaimed', sum(g.area for g in geoms if not any(g.contains(Point(G(p))) for p,_,_ in L)))
