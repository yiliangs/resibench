import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity
from shapely.validation import make_valid

ANG = 40.0
data = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(data['outline'])
CORES = []
for c in data['cores']:
    p = c['polygon']
    poly = Polygon(p) if not isinstance(p, dict) else Polygon(p['exterior'], p.get('holes', []))
    CORES.append((c['type'], poly))

def to_orig(pts):
    a = math.radians(ANG); c, s = math.cos(a), math.sin(a)
    return [[round(x*c - y*s, 2), round(x*s + y*c, 2)] for x, y in pts]

def to_rot(pts):
    a = math.radians(-ANG); c, s = math.cos(a), math.sin(a)
    return [[x*c - y*s, x*s + y*c] for x, y in pts]

def rot_geom(g):
    return affinity.rotate(g, -ANG, origin=(0, 0))

ROUT = rot_geom(OUTLINE)
RCORES = [(t, rot_geom(p)) for t, p in CORES]

def simulate(walls, labels, doors, facade=0.3, verbose=True):
    # walls/labels/doors in ROTATED frame
    inner = ROUT.buffer(-facade, join_style=2)
    solids = [p for _, p in RCORES]
    zero_lines = []
    for w in walls:
        t = w['thickness']; path = w['path']
        if t == 0:
            zero_lines.append(LineString(path))
        else:
            solids.append(LineString(path).buffer(t/2, cap_style=2, join_style=2))
    solid = unary_union(solids)
    usable = inner.difference(solid)
    # split by zero-thickness lines
    for ln in zero_lines:
        usable = usable.difference(ln.buffer(1e-6))
    usable = make_valid(usable)
    polys = []
    if usable.geom_type == 'Polygon':
        polys = [usable]
    elif usable.geom_type == 'MultiPolygon':
        polys = list(usable.geoms)
    elif usable.geom_type == 'GeometryCollection':
        polys = [g for g in usable.geoms if g.geom_type == 'Polygon']
    # assign labels
    assigned = []
    for lab in labels:
        pt = Point(lab['at'])
        hit = None
        for i, p in enumerate(polys):
            if p.covers(pt):
                hit = i; break
        assigned.append((lab, hit, polys[hit].area if hit is not None else 0))
    # group by unit
    units = {}
    public = 0.0
    unlabeled = []
    used = set()
    for lab, hit, area in assigned:
        if hit is None:
            print('  !! label not in any room:', lab)
            continue
        used.add(hit)
        u = lab.get('unit')
        if u is None:
            public += area
        else:
            units.setdefault(u, []).append((lab['type'], area))
    # net excludes balcony
    def net(rooms): return sum(a for t, a in rooms if t != 'balcony')
    for i, p in enumerate(polys):
        if i not in used and p.area > 0.05:
            unlabeled.append((round(p.area, 2), [round(v, 2) for v in p.centroid.coords[0]]))
    if verbose:
        for u in sorted(units):
            rooms = units[u]
            tot = net(rooms)
            bal = sum(a for t, a in rooms if t == 'balcony')
            print(f'UNIT {u}: net={tot:.2f} bal={bal:.1f}  rooms=' + ', '.join(f'{t}:{a:.1f}' for t, a in rooms))
        print(f'PUBLIC corridor total={public:.2f}')
        print(f'unlabeled spaces (>0.05): {unlabeled}')
        print(f'usable total={sum(p.area for p in polys):.2f}, inner={inner.area:.2f}')
    return assigned, polys, units, public, unlabeled
