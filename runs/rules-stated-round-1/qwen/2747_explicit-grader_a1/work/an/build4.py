import sys, math, json
sys.path.insert(0, '/home/agent/work/an')
import geom
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

W, L, DR = [], [], []
def wall(pts, t=0.1):
    W.append({"path": [[round(x,4), round(y,4)] for x,y in pts], "thickness": round(t,4)})
def h(y,x0,x1,t=0.1): wall([(x0,y),(x1,y)],t)
def v(x,y0,y1,t=0.1): wall([(x,y0),(x,y1)],t)
def lab(x,y,t,u=None):
    d={"at":[round(x,4),round(y,4)],"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
def door(x,y,w=0.9,k="room"):
    DR.append({"at":[round(x,4),round(y,4)],"width":w,"kind":k})

XWE=21.09; XEW=22.63; DW=19.67; DE=24.03
YS,YN=-8.09,27.56
WX0=13.80   # west wall end (inside facade band of bumps)

COR = unary_union([
    Polygon([(21.16,YS),(22.58,YS),(22.58,1.49),(21.16,1.49)]),
    Polygon([(21.16,-4.90),(24.95,-4.90),(24.95,-3.60),(21.16,-3.60)]),
])
CORN = unary_union([
    Polygon([(21.16,17.92),(23.30,17.92),(23.30,19.00),(21.16,19.00)]),
    Polygon([(21.16,19.00),(22.58,19.00),(22.58,23.30),(21.16,23.30)]),
    Polygon([(20.70,22.06),(22.58,22.06),(22.58,25.30),(20.70,25.30)]),
    Polygon([(20.70,23.30),(22.58,23.30),(22.58,24.20),(20.70,24.20)]),
    Polygon([(21.16,24.20),(22.58,24.20),(22.58,26.30),(21.16,26.30)]),
])
def corridor_walls(poly, skip):
    for a,b in zip(list(poly.exterior.coords),list(poly.exterior.coords)[1:]):
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        if skip(a,b,mx,my): continue
        dx,dy=b[0]-a[0],b[1]-a[1]; ln=math.hypot(dx,dy)
        nx,ny=dy/ln,-dx/ln
        if poly.contains(Point(mx+nx*0.02,my+ny*0.02)): nx,ny=-nx,-ny
        ex,ey=(b[0]-a[0])/ln*0.05,(b[1]-a[1])/ln*0.05
        wall([(a[0]+nx*0.05-ex,a[1]+ny*0.05-ey),(b[0]+nx*0.05+ex,b[1]+ny*0.05+ey)],0.10)
def sk_s(a,b,mx,my):
    if abs(a[0]-21.16)<1e-6 and abs(b[0]-21.16)<1e-6: return True
    if abs(a[0]-22.58)<1e-6 and abs(b[0]-22.58)<1e-6: return True
    if abs(my-1.49)<1e-6: return True
    if my<YS+0.01: return True
    return False
def sk_n(a,b,mx,my):
    if abs(a[0]-21.16)<1e-6 and abs(b[0]-21.16)<1e-6: return True
    if abs(a[0]-22.58)<1e-6 and abs(b[0]-22.58)<1e-6: return True
    if abs(my-17.92)<1e-6: return True
    return False
corridor_walls(COR,sk_s); corridor_walls(CORN,sk_n)
h(17.87,22.58,23.35,0.10)


v(XWE,YS,23.30,0.14); v(XWE,24.20,YN,0.14)
v(XEW,YS,-4.90,0.10); v(XEW,-3.60,17.92,0.10); v(XEW,19.00,26.30,0.10)

def notch_west(xmin,y0,y1,xwall):
    v(xmin-0.05,y0-0.05,y1+0.05,0.10); h(y0-0.05,xmin-0.05,xwall,0.10); h(y1+0.05,xmin-0.05,xwall,0.10)
def notch_east(xmax,y0,y1,xwall):
    v(xmax+0.05,y0-0.05,y1+0.05,0.10); h(y0-0.05,xwall,xmax+0.05,0.10); h(y1+0.05,xwall,xmax+0.05,0.10)
for (xmin,y0,y1) in [(20.78,2.91,3.86),(20.76,4.72,6.09),(20.54,6.22,7.50),(20.55,10.57,12.34)]:
    notch_west(xmin,y0,y1,XWE)
notch_west(19.42,12.47,13.79,XWE)
v(19.37,14.63,16.47,0.10); v(19.70,14.63,16.47,0.10); h(14.63,19.37,19.70,0.10); h(16.47,19.37,19.70,0.10)
# east shafts lie EAST of divider DE=24.03
for (xmax,y0,y1) in [(24.46,3.57,4.14),(24.46,6.29,7.49),(24.48,11.89,13.16),(24.48,15.33,15.88)]:
    notch_east(xmax,y0,y1,DE)
# shaft crossing divider at y16.01-16.57 (x23.90-24.83)
v(23.85,15.96,16.62,0.10); v(24.88,15.96,16.62,0.10); h(15.96,23.85,24.88,0.10); h(16.62,23.85,24.88,0.10)
# shaft x24.60-24.84 y2.88-3.45
v(24.55,2.83,3.50,0.10); v(24.89,2.83,3.50,0.10); h(2.83,24.55,24.89,0.10); h(3.50,24.55,24.89,0.10)
v(28.55,3.05,3.55,0.20); v(28.55,15.91,16.39,0.20)
wall([(22.64,1.50),(22.64,5.96),(22.86,8.46)],0.10)
wall([(22.81,8.41),(27.15,8.51)],0.10)
wall([(22.58,11.06),(22.76,11.00),(27.13,10.78)],0.10)
v(27.21,8.69,10.73,0.10)
h(-4.465,20.43,21.16,0.25)
h(18.20,20.70,21.98,0.36)
h(23.77,21.96,22.58,0.36)
h(23.58,22.63,23.42,0.10); h(23.96,22.63,23.42,0.10); v(23.42,23.58,23.96,0.10)
for (y0,y1) in [(-0.31,0.25),(8.67,9.19),(17.58,18.13)]:
    v(19.14,y0-0.05,y1+0.05,0.30); h(y0-0.05,19.14,DW,0.10); h(y1+0.05,19.14,DW,0.10)
for _t,_p in geom.CORES:
    _b=_p.bounds
    if _b[0]<15.3 and _b[2]<15.3:
        wall([tuple(q) for q in _p.exterior.coords],0.12)

ROOMS=[]
def R(u,t,x0,y0,x1,y1): ROOMS.append((u,t,x0,y0,x1,y1))
WY=[-8.09,-2.50,10.50,22.00,27.56]
EY=[-8.09,-0.20,17.10,27.56]
for y in WY[1:-1]: h(y,WX0,XWE,0.12)
for y in EY[1:-1]: h(y,XEW,28.80,0.12)

# U0 (1.5R studio) west south -- explicit walls
v(18.55,-7.79,-4.65,0.10); h(-6.40,18.55,21.02,0.10); h(-4.65,18.55,21.02,0.10)
lab(16.5,-3.3,'living',0); lab(16.5,-6.5,'living',0)
lab(19.8,-7.1,'bathroom',0); lab(19.8,-5.5,'kitchen',0); lab(15.9,-4.1,'bathroom',0)
door(21.09,-3.6,0.95,'entrance'); door(18.55,-7.1,0.8); door(19.8,-4.65,0.8); door(16.63,-4.1,0.8)
# U1 (87) west
R(1,'corridor',19.72,-2.45,21.02,10.45)
R(1,'bedroom',14.95,-2.45,19.62,-0.12)
R(1,'living',14.95,-0.02,19.62,3.29)
R(1,'kitchen',14.95,3.39,17.40,5.09)
R(1,'bathroom',17.50,3.39,19.62,4.99)
R(1,'bedroom',14.95,5.19,19.62,7.47)
R(1,'bedroom',14.95,7.57,19.62,9.95)
R(1,'bathroom',14.95,10.05,19.62,10.45)
door(21.09,-1.5,0.95,'entrance'); door(19.67,-1.3,0.8); door(19.67,1.0,0.8)
door(19.67,4.2,0.8); door(19.67,6.3,0.8); door(19.67,8.7,0.8)
door(16.2,3.34,0.8); door(16.2,10.0,0.8)
# U3 (65) west
R(3,'corridor',19.72,13.84,21.02,21.95)
R(3,'living',14.95,12.52,19.62,16.12)
R(3,'bedroom',14.95,16.22,19.62,18.30)
R(3,'bedroom',14.95,18.40,19.62,20.50)
R(3,'bathroom',14.95,20.60,16.70,21.95)
R(3,'kitchen',16.80,20.60,19.62,21.95)
R(3,'bathroom',14.95,12.52,16.25,13.72)
door(21.09,15.0,0.95,'entrance'); door(19.67,14.2,0.8); door(19.67,17.2,0.8)
door(19.67,19.3,0.8); door(19.67,21.2,0.8); door(16.2,20.55,0.8); door(16.30,13.1,0.8)
# U5 (1.5R studio) west north -- explicit walls
v(18.75,22.06,25.35,0.10); h(23.45,18.75,20.65,0.10); h(25.35,18.75,20.65,0.10)
v(20.65,21.96,25.40,0.10)
lab(16.5,23.5,'living',5); lab(18.5,26.5,'living',5)
lab(19.7,22.7,'bathroom',5); lab(19.7,24.4,'kitchen',5); lab(15.9,25.6,'bathroom',5)
door(21.09,26.0,0.95,'entrance'); door(18.75,22.7,0.8); door(19.7,25.35,0.8); door(16.63,25.55,0.8)
# U2 (45) east south
R(2,'bedroom',22.68,-7.79,28.57,-5.00)
R(2,'corridor',22.68,-4.90,26.30,-3.30)
R(2,'bathroom',26.40,-4.90,28.57,-3.30)
R(2,'living',22.68,-3.20,28.57,-0.25)
R(2,'kitchen',26.40,-3.20,28.57,-1.50)
door(22.63,-1.5,0.95,'entrance'); door(24.5,-3.25,0.8); door(25.6,-4.95,0.8)
door(26.35,-4.1,0.8); door(27.4,-1.55,0.8)
# U4 (82) east middle wraps arm
R(4,'corridor',22.68,-0.15,23.98,8.41)
R(4,'corridor',22.68,11.10,23.98,17.05)
R(4,'living',24.08,-0.15,28.57,3.50)
R(4,'bedroom',24.08,3.60,28.57,6.10)
R(4,'bathroom',24.08,6.20,26.30,7.71)
R(4,'kitchen',26.40,6.20,28.57,7.71)
R(4,'corridor',24.08,7.81,28.57,8.41)
R(4,'corridor',27.26,8.51,28.57,11.00)
R(4,'corridor',24.08,11.10,28.57,11.95)
R(4,'bathroom',24.08,11.10,25.68,11.95)
R(4,'bedroom',24.08,12.05,28.57,14.45)
R(4,'bedroom',24.08,14.55,28.57,17.05)
door(22.63,3.0,0.95,'entrance'); door(24.03,1.5,0.8); door(24.03,4.8,0.8)
door(24.03,6.8,0.8); door(27.4,7.76,0.8); door(27.9,8.46,0.8); door(24.03,11.6,0.8); door(25.63,11.6,0.8)
door(27.9,11.05,0.8); door(26.0,11.05,0.8); door(24.03,11.5,0.8); door(24.03,13.2,0.8); door(24.03,15.7,0.8); door(27.5,12.00,0.8)
# U6 (65) east north
R(6,'corridor',22.68,17.15,23.48,26.30)
R(6,'living',23.58,17.15,28.57,20.55)
R(6,'bathroom',23.58,20.65,26.30,22.25)
R(6,'kitchen',26.40,20.65,28.57,22.25)
R(6,'bedroom',23.58,22.35,28.57,24.55)
R(6,'bedroom',23.58,24.65,28.57,27.26)
R(6,'bedroom',21.21,26.40,24.00,27.26)
door(22.63,19.5,0.95,'entrance'); lab(23.0,17.5,'storeroom',6)
door(23.53,17.55,0.8)
door(23.53,18.8,0.8); door(23.53,21.2,0.8)
door(27.4,20.60,0.8); door(23.53,23.3,0.8); door(23.53,25.9,0.8)

lab(21.87,-2.0,'corridor'); lab(24.0,-4.25,'corridor'); lab(21.87,-6.5,'corridor')
lab(25.6,-4.1,'corridor',2)
lab(21.87,20.0,'corridor'); lab(21.87,25.0,'corridor'); lab(20.5,23.75,'corridor')
lab(22.3,18.5,'corridor')
for (u,t,x0,y0,x1,y1) in ROOMS: lab((x0+x1)/2,(y0+y1)/2,t,u)

def autowalls():
    n=len(ROOMS)
    for i in range(n):
        u,t,ax0,ay0,ax1,ay1=ROOMS[i]
        for j in range(i+1,n):
            v2,s,bx0,by0,bx1,by1=ROOMS[j]
            for (lo,hi,ox0,ox1) in [(ax1,bx0,max(ay0,by0),min(ay1,by1)),(bx1,ax0,max(ay0,by0),min(ay1,by1))]:
                if ox1-ox0>0.05 and -0.001<hi-lo<0.451:
                    x=(lo+hi)/2; g=hi-lo
                    if g<0.001: wall([(x,ox0-0.001),(x,ox1+0.001)],0.0)
                    else: wall([(x,ox0-0.05),(x,ox1+0.05)],round(g,3))
            for (lo,hi,oy0,oy1) in [(ay1,by0,max(ax0,bx0),min(ax1,bx1)),(by1,ay0,max(ax0,bx0),min(ax1,bx1))]:
                if oy1-oy0>0.05 and -0.001<hi-lo<0.451:
                    y=(lo+hi)/2; g=hi-lo
                    a0 = WX0 if oy0<16.0 else oy0-0.05
                    if g<0.001: wall([(a0,y),(oy1+0.001,y)],0.0)
                    else: wall([(a0,y),(oy1+0.05,y)],round(g,3))
autowalls()
for (x0,y0,x1,y1) in [(26.40,-3.20,28.57,-1.50),(15.28,-4.60,16.58,-3.64),(15.28,25.10,16.58,26.06),(24.08,11.10,25.68,11.95),(14.95,12.52,16.25,13.72)]:
    wall([(x0-0.05,y0-0.05),(x1+0.05,y0-0.05),(x1+0.05,y1+0.05),(x0-0.05,y1+0.05),(x0-0.05,y0-0.05)],0.10)
