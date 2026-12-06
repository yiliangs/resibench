import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
sys.path.insert(0,'/home/agent/work/dev')
from model import xy, st, OUT, CORE_U, CORES, facade_band

FACADE=0.15
def P(pts): return Polygon([xy(p) for p in pts])
def L(pts): return LineString([xy(p) for p in pts])

# rooms: (unit, type, rot_pts). open edges handled by zero walls separately.
rooms=[]
def add(u,t,pts): rooms.append((u,t,pts))
# U0 southwest
add(0,'bedroom',[(8.4,5.73),(9.6,5.73),(9.6,6.9),(12.2,6.9),(12.2,11.2),(8.4,11.2)])
add(0,'living',[(6.7,5.73),(8.4,5.73),(8.4,6.9),(5.0,6.9),(5.0,11.2),(6.7,11.2)])  # fix shape below
# living should be rect s5.0..8.4 t6.9..11.2 plus protrusion s6.7..8.4 t5.73..6.9
rooms[-1]=(0,'living',[(6.7,5.73),(8.4,5.73),(8.4,11.2),(5.0,11.2),(5.0,6.9),(6.7,6.9)])
add(0,'kitchen',[(2.8,5.73),(4.45,5.73),(4.45,6.9),(5.0,6.9),(5.0,9.6),(2.8,9.6)])
add(0,'bathroom',[(2.8,9.6),(5.0,9.6),(5.0,12.22),(2.8,12.22)])
add(0,'corridor',[(5.0,11.2),(12.2,11.2),(12.2,12.22),(5.0,12.22)])
# U2 northwest
add(2,'bedroom',[(-1.69,6.9),(1.8,6.9),(1.8,11.4),(-1.69,11.4)])
add(2,'bedroom',[(-1.69,11.4),(1.8,11.4),(1.8,15.5),(-1.69,15.5)])
add(2,'corridor',[(1.8,6.9),(2.8,6.9),(2.8,15.5),(1.8,15.5)])
add(2,'bathroom',[(-1.69,15.5),(1.0,15.5),(1.0,19.19),(-1.69,19.19)])
add(2,'living',[(1.0,15.5),(7.04,15.5),(7.04,19.19),(1.0,19.19)])
add(2,'kitchen',[(2.8,12.22),(5.6,12.22),(5.6,15.5),(2.8,15.5)])
add(2,'corridor',[(5.6,12.22),(7.04,12.22),(7.04,15.5),(5.6,15.5)])
add(2,'balcony',[(-2.85,9.03),(-1.69,9.03),(-1.69,11.8),(-2.85,11.8)])
# U1 east
add(1,'kitchen',[(14.18,6.9),(17.6,6.9),(17.6,9.6),(14.18,9.6)])
add(1,'bathroom',[(12.2,9.6),(14.18,9.6),(14.18,12.22),(12.2,12.22)])
add(1,'bathroom',[(14.18,9.6),(15.6,9.6),(15.6,11.8),(14.18,11.8)])
add(1,'corridor',[(14.18,11.8),(17.0,11.8),(17.0,13.79),(15.6,13.79),(15.6,11.8),(14.18,11.8)])  # placeholder
rooms[-1]=(1,'corridor',[(15.6,9.6),(17.0,9.6),(17.0,13.79),(14.18,13.79),(14.18,11.8),(15.6,11.8)])
add(1,'living',[(17.6,6.9),(21.86,6.9),(21.86,12.8),(17.6,12.8)])
add(1,'bedroom',[(11.41,13.79),(14.81,13.79),(14.81,19.19),(11.41,19.19)])
add(1,'bedroom',[(14.81,13.79),(18.21,13.79),(18.21,19.19),(14.81,19.19)])
add(1,'bedroom',[(18.21,13.79),(21.86,13.79),(21.86,19.19),(18.21,19.19)])
add(1,'balcony',[(21.86,10.17),(23.0,10.17),(23.0,12.95),(21.86,12.95)])

# gross areas
for u,t,pts in rooms:
    print(u,t,round(P(pts).area,2))
