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

COR = unary_union([
    Polygon([(21.16,-4.90),(22.58,-4.90),(22.58,1.49),(21.16,1.49)]),
    Polygon([(21.16,-4.90),(24.95,-4.90),(24.95,-3.60),(21.16,-3.60)]),
])
CORN = unary_union([
    Polygon([(21.16,17.92),(23.50,17.92),(23.50,19.00),(21.16,19.00)]),
    Polygon([(21.16,19.00),(22.58,19.00),(22.58,23.30),(21.16,23.30)]),
    Polygon([(19.90,23.30),(22.58,23.30),(22.58,24.20),(19.90,24.20)]),
    Polygon([(21.16,24.20),(22.58,24.20),(22.58,25.60),(21.16,25.60)]),
])
def corridor_walls(poly, skip):
    ext=list(poly.exterior.coords)
    for a,b in zip(ext,ext[1:]):
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        if skip(a,b,mx,my): continue
        dx,dy=b[0]-a[0],b[1]-a[1]; ln=math.hypot(dx,dy)
        nx,ny=dy/ln,-dx/ln
        if poly.contains(Point(mx+nx*0.02,my+ny*0.02)): nx,ny=-nx,-ny
        wall([(a[0]+nx*0.05,a[1]+ny*0.05),(b[0]+nx*0.05,b[1]+ny*0.05)],0.10)
def sk_s(a,b,mx,my):
    if abs(a[0]-21.16)<1e-6 and abs(b[0]-21.16)<1e-6: return True
    if abs(a[0]-22.58)<1e-6 and abs(b[0]-22.58)<1e-6: return True
    if abs(my-1.49)<1e-6: return True
    return False
def sk_n(a,b,mx,my):
    if abs(a[0]-21.16)<1e-6 and abs(b[0]-21.16)<1e-6: return True
    if abs(a[0]-22.58)<1e-6 and abs(b[0]-22.58)<1e-6: return True
    if abs(my-17.92)<1e-6: return True
    return False
corridor_walls(COR,sk_s); corridor_walls(CORN,sk_n)

v(XWE,YS,23.30,0.14); v(XWE,24.20,25.60,0.14)
v(XEW,YS,-4.90,0.10); v(XEW,-3.60,17.92,0.10); v(XEW,19.00,YN,0.10)
v(XEW,25.60,YN,0.10)

def notch_west(xmin,y0,y1,xwall):
    v(xmin-0.05,y0-0.05,y1+0.05,0.10); h(y0-0.05,xmin-0.05,xwall,0.10); h(y1+0.05,xmin-0.05,xwall,0.10)
def notch_east(xmax,y0,y1,xwall):
    v(xmax+0.05,y0-0.05,y1+0.05,0.10); h(y0-0.05,xwall,xmax+0.05,0.10); h(y1+0.05,xwall,xmax+0.05,0.10)
for (xmin,y0,y1) in [(20.78,2.91,3.86),(20.76,4.72,6.09),(20.54,6.22,7.50),(20.55,10.57,12.34)]:
    notch_west(xmin,y0,y1,XWE)
notch_west(19.42,12.47,13.79,XWE)
notch_east(19.65,14.68,16.42,DW)
for (xmin,y0,y1) in [(24.21,3.57,4.14),(24.20,6.29,7.49),(24.20,11.89,13.16),(24.20,15.33,15.88),(23.90,16.01,16.57)]:
    notch_west(xmin,y0,y1,DE)
for (xmax,y0,y1) in [(24.84,2.88,3.45),(24.83,16.01,16.57)]:
    notch_east(xmax,y0,y1,DE)
v(28.55,3.05,3.55,0.20); v(28.55,15.91,16.39,0.20)
h(-4.465,20.43,21.16,0.25)
h(18.20,20.74,21.94,0.30)
h(23.77,21.96,23.42,0.30)
for (y0,y1) in [(-0.31,0.25),(8.67,9.19),(17.58,18.13)]:
    v(19.14,y0-0.05,y1+0.05,0.30); h(y0-0.05,19.14,DW,0.10); h(y1+0.05,19.14,DW,0.10)
for (x0,y0,x1,y1) in [(15.18,-0.31,15.23,-0.02),(15.18,8.67,15.24,8.93),(15.17,17.59,15.24,17.87)]:
    wall([(x0-0.05,y0-0.05),(x1+0.05,y0-0.05),(x1+0.05,y1+0.05),(x0-0.05,y1+0.05),(x0-0.05,y0-0.05)],0.10)

ROOMS=[]
def R(u,t,x0,y0,x1,y1): ROOMS.append((u,t,x0,y0,x1,y1))
WY=[-8.09,-2.84,10.50,22.00,27.56]
EY=[-8.09,0.30,16.70,27.56]
for y in WY[1:-1]: h(y,14.00,XWE,0.12)
for y in EY[1:-1]: h(y,XEW,28.80,0.12)

# U0 (27)
R(0,'bedroom',14.95,-7.79,18.50,-4.94)
R(0,'bathroom',18.60,-7.79,21.02,-6.45)
R(0,'kitchen',18.60,-6.35,21.02,-4.94)
R(0,'living',14.95,-4.84,21.02,-2.90)
R(0,'bathroom',14.95,-4.84,16.25,-3.88)
door(21.09,-3.9,0.95,'entrance'); door(16.7,-4.89,0.8); door(18.55,-7.1,0.8)
door(19.8,-4.89,0.8); door(16.30,-4.3,0.8)
# U1 (87)
R(1,'corridor',19.72,-2.79,21.02,10.45)
R(1,'bedroom',14.95,-2.79,19.62,-0.41)
R(1,'living',14.95,-0.31,19.62,3.29)
R(1,'kitchen',14.95,3.39,17.40,4.99)
R(1,'bathroom',17.50,3.39,19.62,4.99)
R(1,'bedroom',14.95,5.09,19.62,7.47)
R(1,'bedroom',14.95,7.57,19.62,9.95)
R(1,'bathroom',14.95,10.05,17.40,10.45)
R(1,'storeroom',17.50,10.05,19.62,10.45)
door(21.09,-1.5,0.95,'entrance'); door(19.67,-1.6,0.8); door(19.67,1.0,0.8)
door(19.67,4.2,0.8); door(19.67,6.3,0.8); door(19.67,8.7,0.8)
door(16.2,3.34,0.8); door(16.2,10.0,0.8); door(19.67,10.25,0.8)
# U3 (65)
R(3,'corridor',19.72,13.84,21.02,21.95)
R(3,'living',14.95,12.52,19.62,16.12)
R(3,'bedroom',14.95,16.22,19.62,18.60)
R(3,'bedroom',14.95,18.70,19.62,21.08)
R(3,'kitchen',14.95,21.18,17.40,21.95)
R(3,'bathroom',17.50,21.18,19.62,21.95)
door(21.09,15.0,0.95,'entrance'); door(19.67,15.0,0.8); door(19.67,17.4,0.8)
door(19.67,19.9,0.8); door(19.67,21.55,0.8); door(16.2,21.13,0.8)
# U5 (27)
R(5,'bedroom',14.95,22.06,18.50,25.17)
R(5,'bathroom',18.60,22.06,21.02,23.40)
R(5,'kitchen',18.60,23.50,21.02,25.17)
R(5,'living',14.95,25.27,22.53,27.26)
R(5,'bathroom',14.95,25.27,16.25,26.23)
door(21.09,24.2,0.95,'entrance'); door(16.7,25.22,0.8); door(18.55,22.7,0.8)
door(19.8,25.22,0.8); door(16.30,25.75,0.8)
# U2 (45)
R(2,'corridor',22.68,-7.79,23.98,-1.00)
R(2,'bathroom',22.68,-7.79,23.98,-6.00)
R(2,'living',24.08,-7.79,28.57,-4.20)
R(2,'bedroom',24.08,-4.10,28.57,-0.60)
R(2,'kitchen',22.68,-0.90,23.98,0.25)
door(22.63,-3.0,0.95,'entrance'); door(24.03,-6.0,0.8); door(24.03,-2.0,0.8)
door(23.3,-0.95,0.8); door(23.3,-6.9,0.8)
# U4 (82)
R(4,'corridor',22.68,0.35,23.98,6.00)
R(4,'bathroom',22.68,0.35,23.98,2.20)
R(4,'kitchen',22.68,6.10,23.98,8.41)
R(4,'living',24.08,0.35,28.57,4.00)
R(4,'bedroom',24.08,4.10,28.57,7.00)
R(4,'living',24.08,7.10,28.57,8.41)
R(4,'corridor',27.26,8.51,28.57,12.50)
R(4,'bedroom',24.08,11.00,27.16,13.90)
R(4,'bedroom',24.08,14.00,28.57,16.65)
R(4,'bathroom',22.68,11.00,23.98,13.16)
R(4,'corridor',22.68,13.26,23.98,16.65)
door(22.63,3.0,0.95,'entrance'); door(24.03,2.0,0.8); door(24.03,5.5,0.8)
door(24.03,7.8,0.8); door(23.3,6.05,0.8); door(23.3,1.2,0.8)
door(27.9,8.46,0.8); door(27.9,12.55,0.8)
door(24.03,12.5,0.8); door(24.03,15.3,0.8); door(23.3,12.0,0.8)
# U6 (65)
R(6,'corridor',22.68,16.75,23.98,22.00)
R(6,'living',24.08,16.75,28.57,20.60)
R(6,'bedroom',24.08,20.70,28.57,23.90)
R(6,'bedroom',24.08,24.00,28.57,27.26)
R(6,'kitchen',22.68,22.10,23.98,24.60)
R(6,'bathroom',22.68,24.70,23.98,27.26)
door(22.63,18.5,0.95,'entrance'); door(24.03,18.5,0.8); door(24.03,22.3,0.8)
door(24.03,25.6,0.8); door(23.3,22.05,0.8); door(23.3,24.65,0.8)

lab(21.87,-2.0,'corridor'); lab(24.0,-4.25,'corridor')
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
                    if g<0.001: wall([(oy0-0.001,y),(oy1+0.001,y)],0.0)
                    else: wall([(oy0-0.05,y),(oy1+0.05,y)],round(g,3))
autowalls()
for (x0,y0,x1,y1) in [(14.95,-4.84,16.25,-3.88),(14.95,25.27,16.25,26.23)]:
    wall([(x0-0.05,y0-0.05),(x1+0.05,y0-0.05),(x1+0.05,y1+0.05),(x0-0.05,y1+0.05),(x0-0.05,y0-0.05)],0.10)
