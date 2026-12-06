import sys, math, json
sys.path.insert(0, '/home/agent/work/an')
import geom
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

W, L, DR = [], [], []

def wall(pts, t=0.1):
    W.append({"path": [[round(x,4), round(y,4)] for x,y in pts], "thickness": t})
def h(y, x0, x1, t=0.1): wall([(x0,y),(x1,y)], t)
def v(x, y0, y1, t=0.1): wall([(x,y0),(x,y1)], t)
def lab(x, y, t, u=None):
    d = {"at": [round(x,4), round(y,4)], "type": t}
    if u is not None: d["unit"] = u
    L.append(d)
def door(x, y, w=0.9, k="room"):
    DR.append({"at": [round(x,4), round(y,4)], "width": w, "kind": k})

XWE = 21.09; XEW = 22.63
DW  = 19.67; DE  = 24.53
WZ_E = 19.62; HW_W = 19.72
EZ_W = 22.68; EW_E = 24.48; EE_W = 24.58
YS, YN = -8.09, 27.56

# ---- balconies ----
for y0,y1 in [(-2.75,4.30),(6.20,13.22),(15.07,22.16)]:
    v(15.05, y0, y1, 0.45)
h(-8.00, 24.20, 27.10, 0.20)
h(27.47, 24.18, 27.07, 0.20)

# ---- corridor polygon (public) ----
COR = Polygon([(21.16,YS),(22.58,YS),(22.58,-5.15),(24.95,-5.15),(24.95,-3.85),
               (22.58,-3.85),(22.58,1.49),(21.16,1.49)])
CORN = Polygon([(21.16,17.92),(23.50,17.92),(23.50,19.00),(22.58,19.00),
                (22.58,23.30),(22.58,24.20),(21.16,24.20),(21.16,23.30),
                (19.90,23.30),(19.90,24.20),(21.16,24.20),(21.16,27.56),
                (22.58,27.56),(22.58,24.20),(22.58,19.00),(22.58,17.92)])
# simpler: build north corridor as union of rects
CORN = unary_union([
    Polygon([(21.16,17.92),(23.50,17.92),(23.50,19.00),(21.16,19.00)]),
    Polygon([(21.16,19.00),(22.58,19.00),(22.58,23.30),(21.16,23.30)]),
    Polygon([(19.90,23.30),(22.58,23.30),(22.58,24.20),(19.90,24.20)]),
    Polygon([(21.16,24.20),(22.58,24.20),(22.58,27.56),(21.16,27.56)]),
])

def corridor_walls(poly, skip):
    """emit t=0.1 walls just outside each boundary edge (offset into the unit side)."""
    ext = list(poly.exterior.coords)
    for a,b in zip(ext, ext[1:]):
        mx,my = (a[0]+b[0])/2,(a[1]+b[1])/2
        if any(s(a,b,mx,my) for s in skip): continue
        # outward normal
        dx,dy = b[0]-a[0], b[1]-a[1]
        ln = math.hypot(dx,dy)
        nx,ny = dy/ln, -dx/ln   # right normal; polygon CCW -> outward
        if poly.contains(Point(mx+nx*0.02, my+ny*0.02)):
            nx,ny = -nx,-ny
        off=0.05
        wall([(a[0]+nx*off,a[1]+ny*off),(b[0]+nx*off,b[1]+ny*off)],0.10)

def skip_south(a,b,mx,my):
    if abs(a[0]-21.16)<1e-6 and abs(b[0]-21.16)<1e-6: return True   # strip wall covers
    if abs(a[0]-22.58)<1e-6 and abs(b[0]-22.58)<1e-6: return True
    if my < YS+0.01: return True
    if abs(my-1.49)<1e-6: return True   # stair edge
    return False
def skip_north(a,b,mx,my):
    if abs(a[0]-21.16)<1e-6 and abs(b[0]-21.16)<1e-6: return True
    if abs(a[0]-22.58)<1e-6 and abs(b[0]-22.58)<1e-6: return True
    if my > YN-0.01: return True
    if abs(my-17.92)<1e-6: return True
    return False
corridor_walls(COR, [skip_south])
corridor_walls(CORN, [skip_north])

# ---- strip boundary walls (split around corridor bumps) ----
# west strip east wall x=21.09 : present except where corridor bumps west (y23.30-24.20)
v(XWE, YS, 23.30, 0.14)
v(XWE, 24.20, YN, 0.14)
# east strip west wall x=22.63 : except south bump y[-5.15,-3.85] and north bump y[17.92,19.00]
v(XEW, YS, -5.15, 0.10)
v(XEW, -3.85, 17.92, 0.10)
v(XEW, 19.00, YN, 0.10)

# ---- core enclosures ----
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
# shafts crossing the strip walls / inside corridor
h(-4.465,20.43,21.16,0.25)     # south shaft west part inside U0 hall
h(18.20,20.74,21.94,0.30)      # north shaft 1
h(23.77,21.96,23.42,0.30)      # north shaft 2
# west divider shafts x19.0-19.28 : thicken divider locally
for (y0,y1) in [(-0.31,0.25),(8.67,9.19),(17.58,18.13)]:
    v(19.14,y0-0.05,y1+0.05,0.30)
    h(y0-0.05,19.14,DW,0.10); h(y1+0.05,19.14,DW,0.10)

# ================= UNIT LAYOUTS =================
# helper: room rects are CLEAR coords; gaps of 0.10 -> walls t=0.10
ROOMS = []  # (unit,type,x0,y0,x1,y1)
def R(u,t,x0,y0,x1,y1): ROOMS.append((u,t,x0,y0,x1,y1))

# ---- west demising boundaries ----
WY = [-8.09, -2.43, 12.47, 22.90, 27.56]   # U0,U1,U3,U5
EY = [-8.09, 0.30, 16.70, 27.56]           # U2,U4,U6
for y in WY[1:-1]:
    h(y, 14.95, XWE, 0.12)
for y in EY[1:-1]:
    h(y, XEW, 28.75, 0.12)

# ---- U0 (27, 1.5R) west south ----
R(0,'bedroom',15.28,-7.79,18.50,-4.68)
R(0,'bathroom',18.60,-7.79,21.02,-6.45)
R(0,'kitchen',18.60,-6.35,21.02,-4.68)
R(0,'bathroom',15.28,-4.58,16.58,-3.62)
R(0,'living',16.68,-4.58,21.02,-2.48)
R(0,'living',15.28,-3.52,16.58,-2.48)
door(21.09,-3.5,0.95,'entrance')
door(18.40,-7.0,0.8); door(19.8,-4.63,0.8); door(16.0,-3.57,0.8)
door(17.5,-4.63,0.8)

# ---- U1 (87, 4.5R) west ----
R(1,'bedroom',15.28,-2.38,19.62,0.00)
R(1,'corridor',19.72,-2.38,21.02,0.50)
R(1,'living',15.28,0.60,21.02,4.60)
R(1,'kitchen',15.28,4.70,17.40,6.30)
R(1,'bathroom',17.50,4.70,19.62,6.30)
R(1,'corridor',19.72,4.70,21.02,6.30)
R(1,'bedroom',15.28,6.40,17.40,11.20)
R(1,'bedroom',17.50,6.40,19.62,11.20)
R(1,'corridor',19.72,6.40,21.02,12.42)
R(1,'bathroom',15.28,11.30,17.40,12.42)
R(1,'storeroom',17.50,11.30,19.62,12.42)
door(21.09,-1.0,0.95,'entrance')
door(19.67,-1.2,0.8); door(19.67,2.5,0.8); door(19.67,5.5,0.8)
door(19.67,8.5,0.8); door(16.3,4.65,0.8); door(16.3,11.25,0.8)
door(18.5,11.25,0.8)

# ---- U3 (65, 3.5R) west ----
R(3,'living',15.28,12.52,19.37,16.94)
R(3,'corridor',19.72,13.84,21.02,22.85)
R(3,'bedroom',15.28,17.04,19.62,19.42)
R(3,'bedroom',15.28,19.52,19.62,21.90)
R(3,'kitchen',15.28,22.00,17.40,22.85)
R(3,'bathroom',17.50,22.00,19.62,22.85)
door(21.09,15.0,0.95,'entrance')
door(19.67,15.0,0.8); door(19.67,18.2,0.8); door(19.67,20.7,0.8)
door(19.67,22.4,0.8); door(16.3,21.95,0.8)

# ---- U5 (27, 1.5R) west north ----
R(5,'bedroom',15.28,22.95,18.50,26.06)
R(5,'bathroom',18.60,22.95,21.02,24.29)
R(5,'kitchen',18.60,24.39,21.02,26.06)
R(5,'bathroom',15.28,26.16,16.58,27.12)
R(5,'living',16.68,26.16,21.02,27.26)
R(5,'living',15.28,27.22,16.58,27.26)
door(21.09,25.0,0.95,'entrance')
door(18.40,25.3,0.8); door(19.8,26.11,0.8); door(16.0,27.17,0.8)
door(17.5,26.11,0.8)

# ---- U2 (45, 2.5R) east south ----
R(2,'corridor',22.68,-7.79,23.98,-1.00)
R(2,'living',24.08,-7.79,28.57,-4.20)
R(2,'bedroom',24.08,-4.10,28.57,-0.60)
R(2,'kitchen',22.68,-0.90,23.98,0.25)
R(2,'bathroom',22.68,-7.79,23.98,-6.00)
door(22.63,-3.0,0.95,'entrance')
door(24.03,-6.0,0.8); door(24.03,-2.0,0.8); door(23.3,-0.95,0.8)
door(23.3,-6.9,0.8)

# ---- U4 (82, 4.5R) east middle (wraps stair arm) ----
R(4,'corridor',22.68,0.35,23.98,6.00)
R(4,'kitchen',22.68,6.10,23.98,8.41)
R(4,'bathroom',22.68,0.35,23.98,2.20)
R(4,'living',24.08,0.35,28.57,4.00)
R(4,'bedroom',24.08,4.10,28.57,7.00)
R(4,'living',24.08,7.10,28.57,8.41)
R(4,'corridor',27.26,8.46,28.57,12.50)
R(4,'bedroom',24.08,11.00,27.16,13.90)
R(4,'bedroom',24.08,14.00,28.57,16.65)
R(4,'bathroom',22.68,11.00,23.98,13.16)
R(4,'corridor',22.68,13.26,23.98,16.65)
door(22.63,3.0,0.95,'entrance')
door(24.03,2.0,0.8); door(24.03,5.5,0.8); door(24.03,7.8,0.8)
door(23.3,6.05,0.8); door(23.3,1.2,0.8)
door(27.9,8.43,0.8); door(27.9,10.97,0.8)
door(24.03,12.5,0.8); door(24.03,15.3,0.8); door(23.3,12.0,0.8)

# ---- U6 (65, 3.5R) east north ----
R(6,'corridor',22.68,16.75,23.98,22.00)
R(6,'living',24.08,16.75,28.57,20.60)
R(6,'bedroom',24.08,20.70,28.57,23.90)
R(6,'bedroom',24.08,24.00,28.57,27.26)
R(6,'kitchen',22.68,22.10,23.98,24.60)
R(6,'bathroom',22.68,24.70,23.98,27.26)
door(22.63,18.5,0.95,'entrance')
door(24.03,18.5,0.8); door(24.03,22.3,0.8); door(24.03,25.6,0.8)
door(23.3,22.05,0.8); door(23.3,24.65,0.8)

# ---- balcony labels ----
lab(14.3,1.0,'balcony',1); lab(14.3,9.7,'balcony',1); lab(14.3,18.6,'balcony',3)
lab(25.6,-8.7,'balcony',0); lab(25.6,28.3,'balcony',6)
# ---- corridor labels ----
lab(21.87,-2.0,'corridor'); lab(21.87,-6.5,'corridor'); lab(24.0,-4.5,'corridor')
lab(21.87,20.0,'corridor'); lab(21.87,25.5,'corridor'); lab(20.5,23.75,'corridor')
lab(22.3,18.5,'corridor')

# ---- room labels ----
for (u,t,x0,y0,x1,y1) in ROOMS:
    lab((x0+x1)/2,(y0+y1)/2,t,u)

# ---- auto walls between room rects ----
def autowalls():
    n=len(ROOMS)
    for i in range(n):
        u,t,ax0,ay0,ax1,ay1 = ROOMS[i]
        for j in range(i+1,n):
            v2,s,bx0,by0,bx1,by1 = ROOMS[j]
            # vertical gap
            for (lo,hi,ox0,ox1) in [(ax1,bx0,max(ay0,by0),min(ay1,by1)),
                                    (bx1,ax0,max(ay0,by0),min(ay1,by1))]:
                if ox1-ox0 > 0.05 and -0.001 < hi-lo < 0.101:
                    x=(lo+hi)/2
                    if hi-lo < 0.001:
                        wall([(x,ox0-0.001),(x,ox1+0.001)],0.0)
                    else:
                        wall([(x,ox0-0.05),(x,ox1+0.05)],0.10)
            for (lo,hi,oy0,oy1) in [(ay1,by0,max(ax0,bx0),min(ax1,bx1)),
                                    (by1,ay0,max(ax0,bx0),min(ax1,bx1))]:
                if oy1-oy0 > 0.05 and -0.001 < hi-lo < 0.101:
                    y=(lo+hi)/2
                    if hi-lo < 0.001:
                        wall([(oy0-0.001,y),(oy1+0.001,y)],0.0)
                    else:
                        wall([(oy0-0.05,y),(oy1+0.05,y)],0.10)
autowalls()
