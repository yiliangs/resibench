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

def wd(path,t,u,v,wd_=0.85):
    w(path,t); door(u,v,wd_,'room')

# ================= UNIT 3 (north strip) =================
# living(entry) | hall | bedroom ; kitchen & bath as corners with doors
wd([(18.0,6.4),(18.0,9.47)],0.12,18.0,7.6,1.2)   # kitchen|hall
door(18.0,8.7,1.2,'room')                         # living|hall
wd([(25.0,6.4),(25.0,9.47)],0.12,25.0,8.7)       # hall|bedroom
wd([(15.5,6.4),(15.5,8.0)],0.12,15.5,7.2)        # kitchen west
wd([(15.5,8.0),(18.0,8.0)],0.12,16.7,8.0)        # kitchen north
wd([(22.5,6.4),(22.5,8.0)],0.12,22.5,7.2)        # bath west
wd([(22.5,8.0),(25.0,8.0)],0.12,23.7,8.0)        # bath north
lab(14.2,7.6,'living',3)
lab(16.7,7.2,'kitchen',3)
lab(21.0,7.6,'corridor',3)
lab(23.7,7.2,'bathroom',3)
lab(28.7,7.9,'bedroom',3)
door(14.0,ct,1.0,'entrance')

# ================= UNIT 2 (south middle) =================
wd([(20.4,-6.77),(20.4,-2.0)],0.12,20.4,-4.4)
wd([(23.0,-6.77),(23.0,-2.0)],0.12,23.0,-4.4)
wd([(18.15,-2.0),(20.4,-2.0)],0.12,19.2,-2.0)    # bed1|dining
wd([(20.4,-2.0),(23.0,-2.0)],0.12,21.7,-2.0,1.2) # living|dining
wd([(23.0,-2.0),(25.5,-2.0)],0.12,24.1,-2.0)     # bed2|hall
wd([(21.3,1.6),(21.3,4.4)],0.12,21.3,3.0)
wd([(23.6,1.6),(23.6,4.4)],0.12,23.6,3.0)        # bath|hall
wd([(18.15,1.6),(21.3,1.6)],0.12,20.0,1.6)       # kitchen|dining
wd([(21.3,1.6),(23.6,1.6)],0.12,22.4,1.6)        # bath|dining
wd([(23.6,-2.0),(23.6,1.6)],0.12,23.6,0.0,1.2)   # dining|hall
lab(19.2,-4.4,'bedroom',2)
lab(21.7,-4.4,'living',2)
lab(24.1,-4.4,'bedroom',2)
lab(19.7,3.0,'kitchen',2)
lab(22.4,3.0,'bathroom',2)
lab(24.4,0.5,'corridor',2)
lab(20.8,-0.2,'dining',2)
door(24.4,cb,1.0,'entrance')

# ================= UNIT 1 (left) =================
wd([(8.15,6.2),(12.9,6.2)],0.12,9.3,6.2)         # hallN|bedA
wd([(10.6,1.86),(10.6,4.4)],0.12,10.6,3.1)       # kitchen|hallW
w([(8.15,1.86),(11.6,1.86)],0.12)                 # living|kitchen
w([(8.15,4.4),(10.6,4.4)],0.12)                   # kitchen north
w([(13.0,1.86),(15.4,1.86)],0.12)                 # bath1 north
w([(15.4,0.36),(17.95,0.36)],0.12)                # bath2 north
wd([(11.6,-5.4),(11.6,1.86)],0.12,11.6,-2.0,1.2) # living|hallS
w([(11.6,-6.77),(11.6,-5.4)],0.12)
wd([(13.0,-6.77),(13.0,-2.2)],0.12,13.0,-4.5)    # hallS|bedB
w([(15.55,-6.77),(15.55,-2.2)],0.12)              # bedB|bedC
wd([(13.0,-2.2),(17.95,-2.2)],0.12,16.6,-2.2)    # hallstrip|bedC
wd([(13.0,-0.9),(17.95,-0.9)],0.12,14.2,-0.9)    # hallstrip|bath1
door(16.6,-0.9,0.85,'room')                       # hallstrip|bath2
w([(15.4,-0.9),(15.4,1.86)],0.12)                 # bath1 east (separate core pocket)
w([(13.0,-0.9),(13.0,1.86)],0.12)                 # hallS|bath1 west
lab(12.3,3.0,'corridor',1)
lab(10.3,8.4,'bedroom',1)
lab(9.3,3.1,'kitchen',1)
lab(9.8,-2.0,'living',1)
lab(14.2,-4.5,'bedroom',1)
lab(16.7,-4.5,'bedroom',1)
lab(14.2,0.5,'bathroom',1)
lab(16.7,-0.2,'bathroom',1)
door(uL,5.3,1.0,'entrance')

# ================= UNIT 0 (right) =================
wd([(27.84,-2.0),(27.84,0.39)],0.12,27.84,-0.8)  # hall|kitchen
w([(26.2,2.6),(26.2,4.4)],0.12)                   # storeroom east (hall top)
wd([(25.7,2.6),(26.2,2.6)],0.12,25.95,2.6)       # storeroom south
lab(25.95,3.5,'storeroom',0)
w([(36.0,4.6),(36.0,6.4)],0.12)                   # storeroom west (east hall)
wd([(36.0,4.6),(37.6,4.6)],0.12,36.4,4.6)        # storeroom south
lab(36.4,5.5,'storeroom',0)
w([(27.84,0.39),(27.84,1.87)],0.12)               # hall|dining (no door, elevB behind)
wd([(25.5,-2.0),(27.84,-2.0)],0.12,26.6,-2.0,1.2)  # hall|living
wd([(27.84,-2.0),(32.64,-2.0)],0.12,30.0,-2.0,1.2) # living|dining
w([(32.64,-2.0),(33.0,-2.0)],0.12)
wd([(32.64,-6.77),(32.64,-2.0)],0.12,32.64,-3.7)  # living|bedB
wd([(33.0,-2.0),(33.0,1.63)],0.12,33.0,-0.2)     # dining|bedC
wd([(29.8,-2.0),(29.8,0.39)],0.12,29.8,-0.8)     # kitchen|dining
w([(27.84,0.39),(29.8,0.39)],0.12)                # kitchen north
wd([(35.5,-5.41),(35.5,-3.5)],0.12,35.5,-4.4)    # bedB|bath1
w([(35.5,-3.5),(37.72,-3.5)],0.12)
w([(33.0,-2.0),(37.72,-2.0)],0.12)                # bedB north
w([(33.0,1.63),(36.78,1.63)],0.12)                # bedC north
wd([(33.2,1.87),(33.2,4.4)],0.12,33.2,3.1)       # hall2|bath2
w([(35.4,1.87),(35.4,4.4)],0.12)
w([(33.2,1.87),(35.4,1.87)],0.12)
w([(33.2,4.4),(35.4,4.4)],0.12)                   # bath2 north
wd([(32.08,1.87),(33.0,1.87)],0.12,32.5,1.87,1.2) # dining|hall2
lab(36.5,3.0,'corridor',0)
wd([(32.7,6.4),(37.64,6.4)],0.12,35.0,6.4)       # hall2|bedA
lab(26.6,1.0,'corridor',0)
lab(28.6,-0.8,'kitchen',0)
lab(30.4,0.8,'dining',0)
lab(29.0,-4.4,'living',0)
lab(34.0,-3.0,'bedroom',0)
lab(36.6,-4.4,'bathroom',0)
lab(34.8,-0.2,'bedroom',0)
lab(34.3,3.1,'bathroom',0)
lab(35.0,8.5,'bedroom',0)
door(27.0,cb,1.0,'entrance')

def extend(path,m=0.25):
    p=list(path)
    def ext(a,b):
        dx,dy=a[0]-b[0],a[1]-b[1]; L=math.hypot(dx,dy)
        return (a[0]+dx/L*m, a[1]+dy/L*m)
    p[0]=ext(p[0],p[1]); p[-1]=ext(p[-1],p[-2])
    return p

def build():
    facade=OL.difference(OL.buffer(-F))
    bands=[]; splits=[]
    for path,t in WALLS:
        pp=extend(path)
        ls=LineString(pp)
        if t>0: bands.append(ls.buffer(t/2,cap_style=2,join_style=2))
        else: splits.append(ls)
    solid=unary_union([facade]+bands+CORES)
    free=OL.difference(solid)
    from shapely.ops import split as ssplit
    faces=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.02]
    for zl in splits:
        nf=[]
        for g in faces:
            if g.intersects(zl):
                try:
                    parts=ssplit(g,zl)
                    nf.extend([p for p in parts.geoms if p.area>0.02])
                except Exception:
                    nf.append(g)
            else: nf.append(g)
        faces=nf
    return faces,solid

def assign(faces):
    res=[]
    for g in faces:
        hit=None
        for (u,v,typ,unit) in LABELS:
            if g.contains(Point(u,v)):
                hit=(typ,unit); break
        res.append((g,hit))
    return res

if __name__=='__main__':
    faces,solid=build()
    res=assign(faces)
    from collections import defaultdict
    net=defaultdict(float); rooms=defaultdict(list)
    unused=0
    for g,hit in res:
        if hit is None:
            unused+=g.area
            print('UNUSED',round(g.area,2),tuple(round(b,2) for b in g.bounds))
        else:
            typ,unit=hit
            if unit is not None and typ!='balcony': net[unit]+=g.area
            rooms[unit].append((typ,round(g.area,2)))
    for u in sorted(net): print('unit',u,'net',round(net[u],2),rooms[u])
    print('unused',round(unused,2))
    cov=unary_union([g for g,_ in res]+[solid]).intersection(OL).area
    print('coverage',round(cov/OL.area*100,2))
