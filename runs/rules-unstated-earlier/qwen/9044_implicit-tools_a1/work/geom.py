import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize
from shapely import affinity
import numpy as np

DATA = json.load(open('/home/agent/work/input.json'))
TH = 45.9
OX, OY = 24.21, -29.33
FAC = 0.3

def to_local_geom(g):
    q = affinity.rotate(g, -TH, origin=(0,0))
    return affinity.translate(q, -OX, -OY)

def to_global_geom(g):
    q = affinity.translate(g, OX, OY)
    return affinity.rotate(q, TH, origin=(0,0))

def core_poly(c):
    pg = c['polygon']
    if isinstance(pg, dict):
        return Polygon(pg['exterior'], pg['holes'])
    return Polygon(pg)

OUTLINE = to_local_geom(Polygon(DATA['outline']))
INNER = OUTLINE.buffer(-FAC)
CORES = [to_local_geom(core_poly(c)) for c in DATA['cores']]
CORE_U = unary_union(CORES)

def xspan(y):
    inter = OUTLINE.intersection(LineString([[-5,y],[25,y]]))
    segs = [inter] if inter.geom_type=='LineString' else list(getattr(inter,'geoms',[]))
    segs = [s for s in segs if s.length>1e-6]
    if not segs: return None
    # take the widest
    s = max(segs, key=lambda g:g.length)
    xs = [p[0] for p in s.coords]
    return min(xs), max(xs)

def yspan(x):
    inter = OUTLINE.intersection(LineString([[x,-5],[x,65]]))
    segs = [inter] if inter.geom_type=='LineString' else list(getattr(inter,'geoms',[]))
    segs = [s for s in segs if s.length>1e-6]
    if not segs: return None
    s = max(segs, key=lambda g:g.length)
    ys = [p[1] for p in s.coords]
    return min(ys), max(ys)

class Builder:
    def __init__(self):
        self.walls = []   # (path_local, thickness)
        self.labels = []  # (point_local, type, unit)
        self.doors = []   # (point_local, width, kind, dir_local)  dir = wall direction unit vector
    def hw(self, y, x0, x1, t):
        if x0=='L': x0 = xspan(y)[0]+0.15
        if x1=='R': x1 = xspan(y)[1]-0.15
        self.walls.append(([(x0,y),(x1,y)], t))
    def vw(self, x, y0, y1, t):
        if y0=='B': y0 = yspan(x)[0]+0.15
        if y1=='T': y1 = yspan(x)[1]-0.15
        self.walls.append(([(x,y0),(x,y1)], t))
    def poly(self, pts, t):
        self.walls.append((pts, t))
    def lab(self, x, y, typ, unit=None):
        self.labels.append(((x,y), typ, unit))
    def door(self, x, y, w, kind, direction):
        self.doors.append(((x,y), w, kind, direction))

def build_faces(b):
    bands = []
    for path, t in b.walls:
        if t<=0: continue
        ls = LineString(path)
        bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
    wall_u = unary_union(bands) if bands else Polygon()
    free = INNER.difference(wall_u).difference(CORE_U)
    faces = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>1e-6]
    return faces, wall_u

def assign(b, faces):
    res = []
    for f in faces:
        lab = None
        for (p,typ,unit) in b.labels:
            if f.contains(Point(p)):
                lab = (typ,unit); break
        res.append((f, lab))
    return res

def report(b):
    faces, wall_u = build_faces(b)
    asg = assign(b, faces)
    from collections import defaultdict
    net = defaultdict(float); cnt=defaultdict(int)
    unused = 0.0; unlabeled=[]
    for f,lab in asg:
        if lab is None:
            unused += f.area; unlabeled.append((round(f.area,2), tuple(round(v,2) for v in f.centroid.coords[0])))
        else:
            typ,unit = lab
            if unit is not None and typ!='balcony':
                net[unit]+=f.area
            cnt[(unit,typ)]+=1
    print('n faces', len(faces), 'unused', round(unused,2))
    print('unlabeled', sorted(unlabeled, reverse=True)[:20])
    for u in range(6):
        tgt = DATA['programme'][u]['net_area']
        print(f'unit {u}: net {net[u]:.2f} target {tgt} diff {net[u]-tgt:+.2f}')
    return asg, net, unused
