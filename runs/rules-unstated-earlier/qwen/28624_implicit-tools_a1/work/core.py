import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
T = math.radians(20.35)
R = np.array([[math.cos(T), -math.sin(T)], [math.sin(T), math.cos(T)]])
RI = R.T

OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]

def to_rot(p):
    q = R @ np.array(p, dtype=float)
    return (float(q[0]), float(q[1]))

def to_orig(p):
    q = RI @ np.array(p, dtype=float)
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

def rot_poly(poly):
    return Polygon([to_rot(p) for p in poly.exterior.coords])

OUT_R = rot_poly(OUT)
CORES_R = [rot_poly(c) for c in CORES]

def facade_end(p_from, p_dir_target, inset=0.12):
    """extend segment p_from->target until it leaves the outline, pull back inset"""
    a = np.array(p_from, float); b = np.array(p_dir_target, float)
    d = b - a; d = d / np.linalg.norm(d)
    far = a + d * 60
    line = LineString([a, far])
    inter = line.intersection(OUT_R.boundary)
    pts = []
    if inter.is_empty:
        return tuple(b)
    geoms = getattr(inter, 'geoms', [inter])
    for g in geoms:
        if g.geom_type == 'Point':
            pts.append(np.array([g.x, g.y]))
        elif g.geom_type in ('LineString', 'MultiLineString'):
            for gg in getattr(g, 'geoms', [g]):
                for c in gg.coords:
                    pts.append(np.array(c))
    if not pts:
        return tuple(b)
    pts.sort(key=lambda p: np.linalg.norm(p - a))
    last = pts[-1]
    e = last - d * inset
    return (float(e[0]), float(e[1]))

class W:
    def __init__(self, path, t, name=''):
        self.path = [tuple(map(float, p)) for p in path]
        self.t = float(t)
        self.name = name

def band(w):
    if w.t <= 0:
        return None
    return LineString(w.path).buffer(w.t / 2.0, cap_style=2, join_style=2)

def build(walls, facade):
    interior = OUT_R.buffer(-facade, join_style=2)
    bands = []
    for w in walls:
        t = w.t if w.t > 0 else 1e-4
        bands.append(LineString(w.path).buffer(t / 2.0, cap_style=2, join_style=2))
    solid = unary_union(bands + CORES_R)
    free = interior.difference(solid)
    parts = []
    geoms = getattr(free, 'geoms', [free])
    for g in geoms:
        if g.geom_type == 'Polygon' and g.area > 0.02:
            parts.append(g)
    return interior, parts

def report(walls, facade, labels):
    interior, parts = build(walls, facade)
    print('facade', facade, 'interior area', round(interior.area, 2), 'n parts', len(parts))
    used = set()
    tot = {}
    for p in sorted(parts, key=lambda p: -p.area):
        rp = p.representative_point()
        lab = None
        for i, L in enumerate(labels):
            if p.contains(Point(L['at_rot'])):
                lab = L; used.add(i); break
        b = p.bounds
        tag = f"{lab['type']}/u{lab.get('unit','-')}" if lab else 'UNUSED'
        if lab:
            k = lab.get('unit', 'pub')
            if lab['type'] != 'balcony':
                tot[k] = tot.get(k, 0) + p.area
        print(f"{tag:22s} area={p.area:7.2f}  bounds=({b[0]:6.2f},{b[1]:6.2f})-({b[2]:6.2f},{b[3]:6.2f}) rep=({rp.x:6.2f},{rp.y:6.2f})")
    for i, L in enumerate(labels):
        if i not in used:
            print('LABEL NOT MATCHED:', L)
    print('TOTALS', {k: round(v, 2) for k, v in tot.items()})
    return parts
