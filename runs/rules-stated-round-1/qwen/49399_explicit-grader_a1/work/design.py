import json, math
from shapely.geometry import Polygon, LineString, MultiLineString, Point
from shapely.ops import unary_union, polygonize
from shapely import affinity

ANG = math.radians(36.0)
C, S = math.cos(ANG), math.sin(ANG)
def to_uv(p):
    x,y=p; return (x*C+y*S, -x*S+y*C)
def to_xy(p):
    u,v=p; return (u*C-v*S, u*S+v*C)

data=json.loads(open('input.json').read())
OL=Polygon([to_uv(p) for p in data['outline']])
CORES=[Polygon([to_uv(p) for p in c['polygon']]) for c in data['cores']]
F=0.3

# walls in uv: (path, thickness)
WALLS=[]
def w(path,t): WALLS.append((path,t))

# ---- corridor band ----
cb=4.47   # corridor bottom wall center
ct=6.30   # corridor top wall center
uL=13.0; uR=32.6
w([(uL,cb),(uR,cb)],0.14)          # corridor bottom (over cores / unit2)
w([(uL,ct),(uR,ct)],0.20)          # corridor top
w([(uL,4.40),(uL,9.77)],0.20)      # left cap + unit1/unit3 north divider
w([(uR,4.40),(uR,10.85)],0.20)     # right cap + unit3/unit0 north divider

# ---- unit demising (south) ----
u12=18.05   # unit1 | unit2
u20=25.40   # unit2 | unit0
w([(u12,-7.07),(u12,cb)],0.20)
w([(u20,-7.07),(u20,cb)],0.20)

# ---- core walls ----
# stairA east edge already u12 wall (faces 17.95). stairA top = corridor bottom wall.
# stairA west & south edges (unit1 touches):
w([(13.75,1.86),(13.75,4.42)],0.14)   # stairA west
w([(13.75,1.86),(14.75,1.86)],0.14)   # stairA south west part
w([(16.46,1.86),(17.95,1.86)],0.14)   # stairA south east part
# stairA notch (storeroom unit1): walls on notch west/north/east
w([(14.75,1.86),(14.75,3.06),(16.46,3.06),(16.46,1.86)],0.12)
# elevA ring (west+south), unit1 around it
w([(16.52,1.75),(16.52,0.43),(17.95,0.43)],0.14)
# stairB west & south & top (unit0 around): top=corridor bottom wall
w([(27.91,1.87),(27.91,4.40)],0.14)   # stairB west
w([(27.91,1.87),(32.01,1.87)],0.14)   # stairB south
w([(32.01,1.87),(32.01,4.40)],0.14)   # stairB east
# elevB ring west+south+north
w([(27.91,1.74),(27.91,0.39),(29.33,0.39),(29.33,1.74)],0.14)

def build():
    facade=OL.difference(OL.buffer(-F))
    bands=[]
    splits=[]
    for path,t in WALLS:
        ls=LineString(path)
        if t>0:
            bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
        else:
            splits.append(ls)
    solid=unary_union([facade]+bands+CORES)
    free=OL.difference(solid)
    # split by zero-thickness lines
    if splits:
        free=free.difference(unary_union(splits))
    faces=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.01]
    return faces, solid

if __name__=='__main__':
    faces,solid=build()
    faces.sort(key=lambda g:(round(g.centroid.y,1), g.centroid.x))
    tot=0
    for g in faces:
        c=g.centroid
        print(f"area={g.area:7.2f}  c=({c.x:6.2f},{c.y:6.2f})  bounds={tuple(round(b,2) for b in g.bounds)}")
        tot+=g.area
    print('num faces',len(faces),'free total',round(tot,2))
    cov=unary_union(faces+[solid]).intersection(OL).area
    print('coverage', round(cov/OL.area*100,2),'%')
