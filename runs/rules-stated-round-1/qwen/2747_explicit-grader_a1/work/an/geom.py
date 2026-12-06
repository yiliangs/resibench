import sys, math, json
sys.path.insert(0, '/home/agent/work/an')
from data import D
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely.affinity import rotate
import shapely

ANG = 118.42854952617469 - 90.0   # 28.4285...
ROT = -ANG

def to_rot(p):
    x, y = p
    a = math.radians(ROT)
    return (x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a))

def from_rot(p):
    x, y = p
    a = math.radians(-ROT)
    return (x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a))

def poly_rot(coords):
    return Polygon([to_rot(p) for p in coords])

OUT = poly_rot(D['outline'])
CORES = []
for c in D['cores']:
    pg = c['polygon']
    if isinstance(pg, dict):
        ext = [to_rot(p) for p in pg['exterior']]
        holes = [[to_rot(p) for p in h] for h in pg.get('holes', [])]
        p = Polygon(ext, holes)
    else:
        p = Polygon([to_rot(q) for q in pg])
    CORES.append((c['type'], p))
CORE_U = unary_union([p for _, p in CORES])
STAIR = unary_union([p for t, p in CORES if t == 'staircase'])

FACADE = 0.3

def wall_region(walls):
    regs = []
    for w in walls:
        t = w['thickness']
        if t <= 0:
            continue
        ls = LineString(w['path'])
        regs.append(ls.buffer(t/2.0, cap_style=2, join_style=2))
    return unary_union(regs) if regs else Polygon()

def zero_lines(walls):
    return [LineString(w['path']) for w in walls if w['thickness'] <= 0]

def convert(walls, labels, facade=FACADE):
    """Grader-like: polygonize wall centrelines + facade inner ring + core rings,
    then shrink each face by the wall bands / facade / cores."""
    band = OUT.difference(OUT.buffer(-facade))
    wr = wall_region(walls)
    lines = [LineString(w['path']) for w in walls if w['thickness'] > 0]
    lines += zero_lines(walls)
    inner = OUT.buffer(-facade)
    if inner.geom_type == 'Polygon':
        lines.append(LineString(inner.exterior.coords))
    else:
        for g in inner.geoms: lines.append(LineString(g.exterior.coords))
    for t, p in CORES:
        lines.append(LineString(p.exterior.coords))
    faces = list(polygonize(unary_union(lines)))
    polys = []
    for f in faces:
        c = f.difference(wr).difference(band).difference(CORE_U)
        if c.is_empty: continue
        if c.geom_type == 'Polygon': polys.append(c)
        else: polys += [g for g in c.geoms if g.area > 1e-6]
    res = []
    for p in polys:
        if p.area < 1e-6:
            continue
        lab = None
        for L in labels:
            if p.covers(Point(L['at'])):
                lab = L
                break
        res.append((p, lab))
    return res

def report(walls, labels, doors=None):
    res = convert(walls, labels)
    units = {}
    unlab = 0.0
    rows = []
    for p, lab in res:
        if lab is None:
            unlab += p.area
            rows.append(('UNUSED', None, round(p.area, 2), [round(v,2) for v in p.bounds]))
            continue
        u = lab.get('unit')
        t = lab['type']
        rows.append((t, u, round(p.area, 2), [round(v,2) for v in p.bounds]))
        if u is not None and t != 'balcony':
            units[u] = units.get(u, 0.0) + p.area
    return rows, units, unlab
