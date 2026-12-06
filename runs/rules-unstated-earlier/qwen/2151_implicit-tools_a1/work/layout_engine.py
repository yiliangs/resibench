import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize, substring
from shapely import affinity
import geom
from geom import OUTLINE_L, CORES_L, to_world, pt_world

FACADE = 0.3
INNER = OUTLINE_L.buffer(-FACADE, join_style=2)
CORES = unary_union([p for t, p in CORES_L])
FREE = INNER.difference(CORES)

def R(x0, y0, x1, y1):
    return box(x0, y0, x1, y1)

def clip(p):
    return p.intersection(FREE)

# ---- spaces defined to wall centreline boundaries ----
# We'll fill this list in design.py
SPACES = []   # each: dict(unit=int|None, type=str, poly=Polygon, open_to=set())

def add(unit, typ, poly, open_to=()):
    SPACES.append(dict(unit=unit, type=typ, poly=poly, open_to=set(open_to)))

def wall_thickness(a, b):
    # a,b space dicts or None
    if a is None or b is None:
        return 0.1
    ua, ub = a['unit'], b['unit']
    if ua != ub:
        return 0.2
    if b['type'] in a['open_to'] or a['type'] in b['open_to']:
        return 0.0
    return 0.1

def other_side(pt, normal, exclude):
    # sample a point offset along normal; return ('space', idx) / ('core',) / ('facade',) / ('out',)
    for d in (0.03, 0.08):
        q = Point(pt[0] + normal[0]*d, pt[1] + normal[1]*d)
        if CORES.contains(q) or CORES.boundary.distance(q) < 1e-6:
            return ('core',)
        if not INNER.contains(q):
            return ('facade',)
        for i, s in enumerate(SPACES):
            if i == exclude: continue
            if s['poly'].contains(q):
                return ('space', i)
    return ('out',)

def _lines(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    if g.geom_type == 'MultiLineString': return list(g.geoms)
    if g.geom_type == 'GeometryCollection':
        out = []
        for gg in g.geoms: out += _lines(gg)
        return out
    return []

def build_walls():
    walls = []
    n = len(SPACES)
    # space-space shared boundaries
    for i in range(n):
        for j in range(i+1, n):
            shared = SPACES[i]['poly'].boundary.intersection(SPACES[j]['poly'].boundary)
            ls = _lines(shared)
            if not ls: continue
            t = wall_thickness(SPACES[i], SPACES[j])
            for ln in ls:
                if ln.length < 0.02: continue
                cs = list(ln.coords)
                walls.append(dict(path=[[c[0], c[1]] for c in cs], thickness=t))
    # space-core boundaries: edges of each space lying close to a core, offset into the space
    cb = CORES.boundary
    for i, s in enumerate(SPACES):
        geoms = list(getattr(s['poly'], 'geoms', [s['poly']]))
        rings = []
        for g in geoms:
            rings += [g.exterior] + list(g.interiors)
        for ring in rings:
            cs = list(ring.coords)
            for a, b in zip(cs[:-1], cs[1:]):
                if a == b: continue
                ln = LineString([a, b])
                if ln.length < 0.03: continue
                mid = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
                if cb.distance(mid) > 0.06: continue
                # outward normal; skip if another space is on the other side (space-space edge)
                sa = 0.0
                for q in range(len(cs)-1):
                    sa += cs[q][0]*cs[q+1][1] - cs[q+1][0]*cs[q][1]
                sgn = 1.0 if sa > 0 else -1.0
                dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy)
                nx, ny = sgn*dy/L, -sgn*dx/L
                op = Point(mid.x + nx*0.06, mid.y + ny*0.06)
                if any(sp['poly'].contains(op) for k, sp in enumerate(SPACES) if k != i):
                    continue
                t = 0.1
                best = None
                for sign in (1, -1):
                    off = ln.offset_curve(sign * t/2)
                    ols = _lines(off)
                    if not ols: continue
                    ok = all(s['poly'].distance(Point((c[0]+d[0])/2,(c[1]+d[1])/2)) < 1e-6
                             for ol in ols for c, d in zip(list(ol.coords)[:-1], list(ol.coords)[1:]))
                    if ok:
                        best = ols; break
                if best is None: continue
                for ol in best:
                    if ol.length > 0.12:
                        ol = substring(ol, 0.04, ol.length - 0.04)
                    cc = list(ol.coords)
                    walls.append(dict(path=[[c[0], c[1]] for c in cc], thickness=t))
    return walls

def wall_bands(walls):
    bs = []
    for w in walls:
        if w['thickness'] <= 0: continue
        ls = LineString(w['path'])
        bs.append(ls.buffer(w['thickness']/2, cap_style=1, join_style=1))
    return unary_union(bs) if bs else Polygon()

def compute_rooms(walls):
    bands = wall_bands(walls)
    free = FREE.difference(bands)
    polys = list(getattr(free, 'geoms', [free]))
    polys = [p for p in polys if p.area > 0.02]
    return polys

def report(walls):
    polys = compute_rooms(walls)
    # assign labels
    res = []
    for s in SPACES:
        c = s['poly'].representative_point()
        # find the room polygon containing the label point (use centroid-ish)
        best = None
        for p in polys:
            if p.contains(c):
                best = p; break
        if best is None:
            # try any intersection
            cand = [(p.intersection(s['poly']).area, p) for p in polys]
            cand = [c for c in cand if c[0] > 0.01]
            if cand:
                best = max(cand)[1]
        res.append((s, best))
    return res, polys
