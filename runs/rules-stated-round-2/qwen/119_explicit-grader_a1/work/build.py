import math, json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from geom import OUTLINE, CORES, INPUT, rot_frame
from raster import Canvas
import view as V

FACADE = 0.25
WALLS = []   # (path_world, thickness)
SEEDS = []   # (world_point, type, unit)
DOORS = []   # (world_point, width, kind)

RWtw, RWtl = rot_frame((19.08,19.65), -11.5)
def rw(u,w): return RWtw((u,-w))
LWtw, LWtl = rot_frame((12.05,29.99), -56.7)
def lw(s,t): return LWtw((s,-t))

def wall(pts, t=0.12):
    WALLS.append((pts,t))
def seed(p, typ, unit=None):
    SEEDS.append((p,typ,unit))
def door(p, width=0.9, kind='room'):
    DOORS.append((p,width,kind))

def band(pts,t):
    return LineString(pts).buffer(t/2, cap_style=2, join_style=2)

def compute_faces():
    inner = OUTLINE.buffer(-FACADE)
    bands = unary_union([band(p,t) for p,t in WALLS if t>0])
    free = inner.difference(bands).difference(unary_union(CORES))
    faces = [g for g in polygonize(unary_union([free.boundary])) if g.area>0.3]
    # polygonize of free boundary may not split; use free.geoms
    if free.geom_type=='MultiPolygon':
        faces=list(free.geoms)
    elif free.geom_type=='Polygon':
        faces=[free]
    return faces

def assign(faces):
    out=[]
    for f in faces:
        lab=None
        for p,typ,u in SEEDS:
            if f.contains(Point(p)):
                lab=(typ,u); break
        out.append((f,lab))
    return out

def render(faces, path='plan.png'):
    cv=V.base()
    cols={0:(255,230,200),1:(210,235,210),2:(210,225,245),3:(245,215,230),4:(235,235,200),5:(220,220,240),None:(245,245,245)}
    for f,lab in faces:
        u = lab[1] if lab else None
        cv.fill_poly([V.Ti(p) for p in f.exterior.coords], cols.get(u,(240,240,240)))
    for p,t in WALLS:
        pts=[V.Ti(q) for q in p]
        w=max(1,int(t*V.SCALE))
        for a,b in zip(pts,pts[1:]): cv.line(a,b,(30,30,30),w)
    for f,lab in faces:
        c=f.representative_point()
        x,y=V.Ti((c.x,c.y))
        if lab:
            t=lab[0][0].upper(); u=lab[1]
            cv.text(x-6,y-8, f'{t}{u if u is not None else ""}',(0,0,0))
            cv.text(x-6,y+1, f'{f.area:.0f}',(120,0,0))
    for p,w,k in DOORS:
        x,y=V.Ti(p); cv.line((x-3,y),(x+3,y),(0,150,0),2)
    cv.save(path)

if __name__=='__main__':
    faces=compute_faces()
    fa=assign(faces)
    render(fa)
    tot={}
    for f,lab in fa:
        if lab and lab[1] is not None:
            tot[lab[1]]=tot.get(lab[1],0)+f.area
    print('unlabelled area', round(sum(f.area for f,l in fa if l is None),1))
    for u in sorted(tot): print('unit',u,'net',round(tot[u],1))
