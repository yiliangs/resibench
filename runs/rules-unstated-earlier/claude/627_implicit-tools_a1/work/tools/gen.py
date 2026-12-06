import json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
D=json.load(open('/home/agent/work/tools/input.json'))
O=Polygon(D['outline']); F=0.4
def r(v): return round(v,2)
def cut(line):
    # return intersection points of an infinite-ish line with outline boundary
    return line.intersection(O.exterior)
def fx(y, side):  # x of facade band middle at height y
    pts=cut(LineString([(-5,y),(25,y)]))
    xs=sorted(p.x for p in getattr(pts,'geoms',[pts]))
    return xs[0]+F/2 if side=='W' else xs[-1]-F/2
def fy(x, side):
    pts=cut(LineString([(x,-5),(x,40)]))
    ys=sorted(p.y for p in getattr(pts,'geoms',[pts]))
    return ys[0]+F/2 if side=='S' else ys[-1]-F/2
W=[]
def wall(path,t): W.append({"path":[[r(a),r(b)] for a,b in path],"thickness":t})
def H(y,x0,x1,t,ylo=None):
    if x0=='W': x0=fx(y,'W')
    if x1=='E': x1=fx(y,'E')
    wall([(x0,y),(x1,y)],t)
def V(x,y0,y1,t):
    if y0=='S': y0=fy(x,'S')
    if y1=='N': y1=fy(x,'N')
    wall([(x,y0),(x,y1)],t)
L=[];DR=[]
def lab(x,y,t,u=None):
    d={"at":[r(x),r(y)],"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
def door(x,y,w=0.9,k="room"): DR.append({"at":[r(x),r(y)],"width":w,"kind":k})

DEM=0.25; INT=0.12; ST=0.2; o=0.09
# ---- demising between halves
H(17.2,1.0,13.6,0.3)
# shaft ring
wall([(1.2,16.54),(1.69,16.54),(1.69,17.12),(1.2,17.12),(1.2,16.54)],0.2)

# ================= TOP HALF =================
xw=lambda y: 5.01+(y-23.21)*0.11/6.29-o
xe=lambda y: 7.74+(y-23.17)*0.11/6.28+o
yN=29.5+o  # north wall ~
wall([(xw(17.2),17.2),(xw(29.59),29.59),(xe(29.54),29.54),(xe(17.2),17.2)],ST)
yL=21.5  # landing south wall
H(yL,xw(yL),xe(yL),ST)
xd=6.4  # W/E split in north strip
V(xd,29.56,'N',DEM)
# unit0 (W)
yB1=20.8; xH=3.3; yK=27.0; yBa=24.6
H(yB1,'W',xw(yB1),INT)
V(xH,yB1,yK,INT)
H(yBa,'W',xH,INT)
H(yK,'W',xH,INT)
H(yK,xH,xw(yK),0)        # hall/kitchen open
H(29.6,'W',xw(29.59),0)  # kitchen/living
lab(2.5,31.8,'living',0); lab(2.5,28.3,'kitchen',0); lab(4.1,24,'corridor',0)
lab(1.8,25.8,'bathroom',0); lab(1.8,22.7,'bedroom',0); lab(2.5,19,'bedroom',0)
door(xw(22.35),22.35,1.0,'entrance'); door(xH,25.8,0.8); door(xH,22.0,0.9); door(4.1,yB1,0.9)
# unit2 (E)
xH2=9.45; yLv=27.6; yb1=24.2; yb2=20.8; yWC=19.6
V(xH2,17.2,yLv,INT)
H(yLv,xH2,'E',INT)
H(yLv,xe(yLv),xH2,0)
V(xH2,29.6,'N',0)
H(29.6,xe(29.6),xH2,0)
H(yb1,xH2,'E',INT); H(yb2,xH2,'E',INT)
H(yWC,xw(yWC),xe(yWC),INT)
lab(11.3,31.8,'living',2); lab(7.9,31.8,'kitchen',2); lab(8.65,23,'corridor',2)
lab(11.3,26,'bedroom',2); lab(11.3,22.5,'bedroom',2); lab(11.3,19,'bedroom',2)
lab(6.3,20.5,'bathroom',2); lab(6.3,18.4,'bathroom',2)
lab(6.4,22.3,'corridor')
door(xe(22.35),22.35,1.0,'entrance'); door(xH2,26.0,0.9); door(xH2,22.5,0.9); door(xH2,19.5,0.9)
door(xe(20.5),20.5,0.8); door(xe(18.4),18.4,0.8)

# ================= BOTTOM HALF =================
bw=lambda y: 6.31+(y-4.94)*0.11/6.28-o
be=lambda y: 9.02+(y-4.89)*0.11/6.29+o
wall([(bw(17.2),17.2),(bw(4.85),4.85),(be(4.8),4.8),(be(17.2),17.2)],ST)
yL2=12.95
H(yL2,bw(yL2),be(yL2),ST)
xd2=7.7
V(xd2,'S',4.83,DEM)
# unit1 (W')
yK2=7.4; xh=4.6; yBa2=9.8; yB12=13.6
H(4.85,'W',bw(4.85),0)
H(yK2,'W',xh,INT); H(yK2,xh,bw(yK2),0)
V(xh,yK2,yB12,INT)
H(yBa2,'W',xh,INT)
H(yB12,'W',bw(yB12),INT)
lab(4.5,2.5,'living',1); lab(3.5,6.1,'kitchen',1); lab(5.4,10.5,'corridor',1)
lab(3,8.6,'bathroom',1); lab(3,11.7,'bedroom',1); lab(3.8,15.3,'bedroom',1)
door(bw(12.1),12.1,1.0,'entrance'); door(xh,8.6,0.8); door(xh,11.7,0.9); door(5.4,yB12,0.9)
# unit3 (E')
xh2=10.75; yLv2=7.7; yc1=10.8; yc2=13.9; ywc2=15.0
V(xh2,yLv2,17.2,INT)
H(yLv2,xh2,'E',INT); H(yLv2,be(yLv2),xh2,0)
V(xh2,'S',4.8,0)
H(4.8,be(4.8),xh2,0)
H(yc1,xh2,'E',INT); H(yc2,xh2,'E',INT)
H(ywc2,bw(ywc2),be(ywc2),INT)
lab(12.5,3,'living',3); lab(9.2,2.5,'kitchen',3); lab(9.95,11,'corridor',3)
lab(12.6,9.2,'bedroom',3); lab(12.6,12.3,'bedroom',3); lab(12.6,15.5,'bedroom',3)
lab(7.7,14,'bathroom',3); lab(7.7,16.1,'bathroom',3)
lab(7.7,12.1,'corridor')
door(be(12.1),12.1,1.0,'entrance'); door(xh2,9.2,0.9); door(xh2,12.3,0.9); door(xh2,15.5,0.9)
door(be(14.0),14.0,0.8); door(be(16.1),16.1,0.8)

out={"facade":F,"walls":W,"labels":L,"doors":DR}
json.dump(out,open('/home/agent/work/layout.json','w'))
