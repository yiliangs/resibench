import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
a = np.array([11.59, 0.0]); b = np.array([26.66, 45.29])
u = (b - a) / np.linalg.norm(b - a); v = np.array([u[1], -u[0]])
R = np.array([u, v])
def fwd(p): return np.asarray(p) @ R.T
def inv(q): return np.asarray(q) @ R
OUT = Polygon(fwd(D['outline']))
CORES = [Polygon(fwd(c['polygon'])) for c in D['cores']]
# stairA idx2, stairB idx0, stairC idx1, elevA idx3, elevB idx4
stairA, stairB, stairC, elevA, elevB = CORES[2], CORES[0], CORES[1], CORES[3], CORES[4]

FAC = 0.25
DEM = 0.2   # demising / core wall
PART = 0.1  # partition

def r2(x): return round(float(x), 2)

class Plan:
    def __init__(self):
        self.walls = []   # (list of (s,t), thickness)
        self.rooms = []   # (unit, type, label(s,t))
        self.doors = []   # (s,t,width,kind)
    def wall(self, pts, th=PART):
        self.walls.append(([(float(s),float(t)) for s,t in pts], th))
    def room(self, unit, typ, s, t):
        self.rooms.append((unit, typ, (float(s), float(t))))
    def door(self, s, t, w, kind):
        self.doors.append((float(s), float(t), float(w), kind))

def build_faces(plan):
    # facade band
    inner = OUT.buffer(-FAC, join_style=2)
    # wall polygons
    wp = []
    for pts, th in plan.walls:
        if th <= 0:
            continue
        ls = LineString(pts)
        wp.append(ls.buffer(th/2.0, cap_style=2, join_style=2))
    wallunion = unary_union(wp) if wp else Polygon()
    coreunion = unary_union(CORES)
    # zero-thickness walls act as separators (lines)
    zerolines = [LineString(pts) for pts, th in plan.walls if th <= 0]
    # region available for rooms
    avail = inner.difference(coreunion).difference(wallunion)
    # split by zero lines
    if zerolines:
        ml = unary_union(zerolines)
        avail = avail.difference(ml.buffer(1e-9))
    faces = []
    geoms = avail.geoms if hasattr(avail, 'geoms') else [avail]
    for g in geoms:
        if isinstance(g, Polygon) and g.area > 0.02:
            faces.append(g)
    return faces, inner, wallunion

def assign(plan, faces):
    res = []
    for unit, typ, (s,t) in plan.rooms:
        p = Point(s,t)
        hit = None
        for f in faces:
            if f.covers(p):
                hit = f; break
        if hit is None:
            # nearest face
            best = min(faces, key=lambda f: f.distance(p))
            print(f'WARN label {unit}/{typ} at {s},{t} not in face; dist {best.distance(p):.3f}')
            hit = best
        res.append((unit, typ, hit))
    return res

def report(plan):
    faces, inner, wallunion = build_faces(plan)
    res = assign(plan, faces)
    used = set()
    units = {}
    print('--- rooms ---')
    for unit, typ, f in res:
        used.add(id(f))
        units.setdefault(unit, []).append((typ, f))
        print(f'u{unit} {typ:10s} area={f.area:6.2f}')
    print('--- unit nets & hull ---')
    for unit, rl in sorted(units.items(), key=lambda kv: (kv[0] is None, kv[0])):
        net = sum(f.area for typ,f in rl if typ!='balcony')
        polys = [f for typ,f in rl if typ!='balcony']
        hull = unary_union(polys).convex_hull.area
        print(f'u{unit} net={net:6.2f} hull={hull:6.2f} fill={net/hull:.3f}')
    unused = inner.difference(unary_union(CORES)).difference(wallunion)
    ua = unused.area - sum(f.area for f in faces if id(f) in used)
    print('unused approx', round(unused.area,2), 'labelled', round(sum(f.area for f in faces if id(f) in used),2))
    print('total faces area', round(sum(f.area for f in faces),2), 'inner', round(inner.area,2))
    return res, faces

def export(plan, path='/home/agent/work/layout.json'):
    walls = [{'path': [[r2(x) for x in inv(p)] for p in pts], 'thickness': th} for pts,th in plan.walls]
    labels = [{'at': [r2(x) for x in inv((s,t))], 'type': typ, **({'unit': unit} if unit is not None else {})} for unit,typ,(s,t) in plan.rooms]
    doors = [{'at': [r2(x) for x in inv((s,t))], 'width': w, 'kind': kind} for s,t,w,kind in plan.doors]
    obj = {'facade': FAC, 'walls': walls, 'labels': labels, 'doors': doors}
    json.dump(obj, open(path,'w'))
    return obj
