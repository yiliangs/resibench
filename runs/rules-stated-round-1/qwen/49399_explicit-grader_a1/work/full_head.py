import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize
from shapely import affinity

ANG=math.radians(36.0); C,S=math.cos(ANG),math.sin(ANG)
def to_uv(p): x,y=p; return (x*C+y*S,-x*S+y*C)
def to_xy(p): u,v=p; return (u*C-v*S,u*S+v*C)
data=json.loads(open('input.json').read())
OL=Polygon([to_uv(p) for p in data['outline']])
CORES=[Polygon([to_uv(p) for p in c['polygon']]) for c in data['cores']]
F=0.35
WALLS=[]; LABELS=[]; DOORS=[]
def w(path,t): WALLS.append((path,t))
def lab(u,v,typ,unit=None): LABELS.append((u,v,typ,unit))
def door(u,v,wd,kind): DOORS.append((u,v,wd,kind))

# ================= corridor / demising =================
cb=4.47; ct=6.30; uL=13.0; uR=32.6
w([(uL,cb),(uR,cb)],0.14)
w([(uL,ct),(uR,ct)],0.20)
w([(uL,4.40),(uL,9.77)],0.20)
w([(uR,4.40),(uR,10.85)],0.20)
u12=18.05; u20=25.60
w([(u12,-7.07),(u12,cb)],0.20)
w([(u20,-7.07),(u20,cb)],0.20)
# core walls
w([(13.75,1.86),(13.75,4.42)],0.14)
w([(13.75,1.86),(14.75,1.86)],0.14)
w([(16.46,1.86),(17.95,1.86)],0.14)
w([(14.75,1.86),(14.75,3.06),(16.46,3.06),(16.46,1.86)],0.12)
w([(16.52,1.75),(16.52,0.43),(17.95,0.43)],0.14)
w([(27.91,1.87),(27.91,4.40)],0.14)
w([(27.91,1.87),(32.01,1.87)],0.14)
w([(32.01,1.87),(32.01,4.40)],0.14)
w([(27.91,1.74),(27.91,0.39),(29.33,0.39),(29.33,1.74)],0.14)
w([(27.91,1.74),(29.33,1.74)],0.14)
lab(22.0,5.3,'corridor')
# corridor -> stair doors
door(15.8,cb,1.3,'room')   # into stairA
door(30.0,cb,1.3,'room')   # into stairB

