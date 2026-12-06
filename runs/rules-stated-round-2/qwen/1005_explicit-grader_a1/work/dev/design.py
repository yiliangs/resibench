import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize, snap
from shapely import affinity
sys.path.insert(0,'/home/agent/work/dev')
from model import xy, st, OUT, CORE_U, CORES, facade_band, simulate, R

FACADE=0.2
# room polygons in rotated coords (s,t). list of (unit,type,poly_rot, open_edges)
# We'll build walls by collecting all room edges; edges on outline->facade; shared edges->wall.
def poly(pts): return Polygon([xy(p) for p in pts])

rooms=[]  # (unit, type, rot_pts)
def add(u,t,pts): rooms.append((u,t,pts))

# ---- U0 ----
add(0,'bedroom',[(3.3,5.73),(4.45,5.73),(4.45,6.9),(7.04,6.9),(7.04,11.0),(3.3,11.0)])
add(0,'kitchen',[(6.7,5.73),(9.6,5.73),(9.6,8.6),(6.7,8.6)])
add(0,'living',[(9.0,6.9),(12.5,6.9),(12.5,11.0),(9.0,11.0)])
add(0,'corridor',[(5.2,11.0),(12.5,11.0),(12.5,12.22),(5.2,12.22)])
add(0,'corridor',[(3.3,12.22),(5.2,12.22),(5.2,13.2),(3.3,13.2)])  # B hall - will merge? separate label same type
add(0,'bathroom',[(3.3,13.2),(5.2,13.2),(5.2,15.5),(3.3,15.5)])
# ---- U2 ----
add(2,'living',[(-1.69,6.9),(1.5,6.9),(1.5,5.73),(3.3,5.73),(3.3,11.0),(-1.69,11.0)])
add(2,'kitchen',[(-1.69,11.0),(1.2,11.0),(1.2,13.8),(-1.69,13.8)])
add(2,'bedroom',[(-1.69,13.8),(3.3,13.8),(3.3,19.19),(-1.69,19.19)])  # big north bedroom? split later
add(2,'bedroom',[(3.3,15.5),(7.04,15.5),(7.04,19.19),(3.3,19.19)])
add(2,'bathroom',[(5.0,12.22),(7.04,12.22),(7.04,15.5),(5.0,15.5)])
add(2,'balcony',[(-2.85,9.03),(-1.69,9.03),(-1.69,11.8),(-2.85,11.8)])
# ---- U1 ----
add(1,'living',[(17.5,6.9),(21.86,6.9),(21.86,10.17),(23.0,10.17),(23.0,12.95),(21.86,12.95),(21.86,12.5),(17.5,12.5)])
add(1,'kitchen',[(14.18,6.9),(17.5,6.9),(17.5,10.0),(14.18,10.0)])
add(1,'bedroom',[(12.5,6.9),(14.18,6.9),(14.18,10.82),(12.5,10.82)])  # no facade! fix later
add(1,'corridor',[(14.18,13.79),(17.7,13.79),(17.7,15.3),(14.18,15.3)])
add(1,'bedroom',[(17.7,15.3),(21.86,15.3),(21.86,19.19),(17.7,19.19)])
add(1,'bedroom',[(14.3,15.3),(17.7,15.3),(17.7,19.19),(14.3,19.19)])
add(1,'bathroom',[(12.81,15.3),(14.3,15.3),(14.3,19.19),(12.81,19.19)])
add(1,'bathroom',[(11.41,18.6),(12.81,18.6),(12.81,19.19),(11.41,19.19)])
add(1,'balcony',[(21.86,10.17),(23.0,10.17),(23.0,12.95),(21.86,12.95)])

# This is rough; just print room gross areas to sanity check
for u,t,pts in rooms:
    p=poly(pts)
    print(u,t,round(p.area,2))
