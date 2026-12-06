import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union, polygonize
from shapely import affinity

INP = json.load(open('/home/agent/work/input.json'))
a = (0.90347, 0.42857); b = (-0.42857, 0.90347)
def fwd(p): return (p[0]*a[0]+p[1]*a[1], p[0]*b[0]+p[1]*b[1])
def inv(q): return (q[0]*a[0]+q[1]*b[0], q[0]*a[1]+q[1]*b[1])
def R(x,y): return inv((x,y))   # rotated->world

FAC = 0.34
walls = []   # (path in st, thickness)
def W(pts, th): walls.append((pts, th))
labels = []  # (s,t,type,unit)
def L(s,t,ty,u=None): labels.append((s,t,ty,u))
doors = []   # (s,t,width,kind)
def D(s,t,w,k): doors.append((s,t,w,k))

# ---- demising / core walls ----
W([(10.34,3.3),(14.63,3.3)],0.2)          # unit1 top (corridor side)
W([(14.5,4.6),(18.65,4.6)],0.2)           # unit1 top (unit0 side)
W([(14.63,3.3),(14.63,11.15)],0.2)        # unit0 left (corridor + stair)
W([(10.34,11.15),(14.63,11.15)],0.2)      # stair top
# shaft wrap
W([(11.34,11.52),(11.34,12.33)],0.15)
W([(10.34,12.33),(11.34,12.33)],0.15)
W([(10.34,11.52),(11.34,11.52)],0.15)
# ---- unit0 internal ----
W([(16.6,6.3),(16.6,11.15)],0.12)         # living | baths
W([(16.6,11.15),(19.2,11.15)],0.12)       # bath1 | living ext
W([(16.6,8.5),(19.2,8.5)],0.12)           # bath1 | bath2
W([(16.6,6.3),(19.2,6.3)],0.12)           # bath2 | living
W([(9.6,13.5),(13.7,13.5)],0.12)          # living ext | bedB
W([(13.7,13.5),(15.07,13.5)],0.0)         # living ext | hall (open)
W([(15.07,13.5),(18.52,13.5)],0.12)       # living ext | kitchen
W([(13.7,13.5),(13.7,21.11)],0.12)        # hall left
W([(15.07,13.5),(15.07,21.11)],0.12)      # hall right
W([(9.6,17.2),(13.7,17.2)],0.12)          # bedA | bedB
W([(15.07,17.2),(18.52,17.2)],0.12)       # bedC | kitchen
W([(18.52,17.2),(18.52,21.11)],0.2)       # bedC | balcony D / facade
# ---- unit1 internal ----
W([(14.5,-4.9),(14.5,2.3)],0.12)          # living/kitchen/bath | bedroom
W([(9.6,0.0),(14.5,0.0)],0.0)             # living open to hall+kitchen
W([(14.5,2.3),(18.65,2.3)],0.12)          # bedroom | storeroom
W([(14.5,2.3),(14.5,4.6)],0.12)           # bath | storeroom (left)
W([(12.0,0.0),(12.0,1.6)],0.0)            # hall open to kitchen
W([(12.0,1.6),(12.0,3.3)],0.12)           # hall | bath
W([(12.0,1.6),(14.5,1.6)],0.12)           # kitchen | bath
W([(18.6,-0.88),(18.6,4.05)],0.2)         # unit1 | balcony B+C

# ---- labels ----
L(15.5,9.0,'living',0)        # unit0 living (right strip + extension, one room)
L(17.4,9.8,'bathroom',0)
L(17.4,7.4,'bathroom',0)
L(14.4,17.0,'corridor',0)     # hall
L(12.0,19.0,'bedroom',0)      # bedA
L(12.0,15.3,'bedroom',0)      # bedB
L(16.8,19.0,'bedroom',0)      # bedC
L(16.8,15.3,'kitchen',0)
L(19.6,20.0,'balcony',0)      # D
L(12.5,-2.2,'living',1)
L(16.4,-1.0,'bedroom',1)
L(11.3,1.5,'corridor',1)      # hall
L(13.2,2.45,'bathroom',1)
L(13.2,0.8,'kitchen',1)
L(16.5,3.4,'storeroom',1)
L(20.0,1.0,'balcony',1)       # B+C
L(12.5,5.6,'corridor')        # public landing

# ---- doors ----
D(11.3,3.3,0.95,'entrance')   # unit1
D(14.63,5.6,0.95,'entrance')  # unit0
D(16.6,9.8,0.8,'room')        # bath1
D(16.6,7.4,0.8,'room')        # bath2
D(13.7,19.0,0.8,'room')       # bedA
D(13.7,15.3,0.8,'room')       # bedB
D(15.07,19.0,0.8,'room')      # bedC
D(15.07,15.3,0.8,'room')      # kitchen0
D(18.52,20.0,0.8,'room')      # balcony D
D(14.5,-2.0,0.8,'room')       # bed1
D(12.0,2.45,0.8,'room')        # bath1u
D(16.5,2.3,0.8,'room')        # storeroom
D(18.6,-0.4,0.8,'room')       # balcony B

out = Polygon(INP['outline'])
core_polys=[]
for c in INP['cores']:
    pg=c['polygon']
    if isinstance(pg,dict): core_polys.append(Polygon(pg['exterior'],pg['holes']))
    else: core_polys.append(Polygon(pg))
cores=unary_union(core_polys)
band = out.difference(out.buffer(-FAC))
wbands=[LineString([R(*pt) for pt in p]).buffer(max(th/2,0.0005),cap_style=2) for p,th in walls]
solid=unary_union([band,cores]+wbands)
free=out.difference(solid)
faces=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
print("n faces",len(faces),"free area",free.area)
# assign labels
import collections
unit_area=collections.defaultdict(float)
claimed=0
for f in faces:
    hit=None
    for s,t,ty,u in labels:
        if f.contains(Point(R(s,t))):
            hit=(ty,u);break
    if hit:
        claimed+=f.area
        ty,u=hit
        if u is not None and ty!='balcony': unit_area[u]+=f.area
        print(f"  {ty:9s} u={u} area={f.area:6.2f}")
    else:
        print(f"  UNCLAIMED area={f.area:6.2f} centroid={f.centroid.x:.2f},{f.centroid.y:.2f}")
cov=(claimed+solid.area)/out.area
print("coverage approx",round(cov,4))
print("unit net areas",dict(unit_area))
print("targets: u0 89 (80.1-97.9), u1 61 (54.9-67.1)")

# ---- emit layout.json ----
def r2(v): return round(v+0.0,2)
outj={"facade":FAC,"walls":[],"labels":[],"doors":[]}
for p,th in walls:
    outj["walls"].append({"path":[[r2(x),r2(y)] for x,y in (R(*pt) for pt in p)],"thickness":th})
for s,t,ty,u in labels:
    x,y=R(s,t); d={"at":[r2(x),r2(y)],"type":ty}
    if u is not None: d["unit"]=u
    outj["labels"].append(d)
for s,t,w,k in doors:
    x,y=R(s,t); outj["doors"].append({"at":[r2(x),r2(y)],"width":w,"kind":k})
json.dump(outj,open('/home/agent/work/layout.json','w'))
print("wrote layout.json")
