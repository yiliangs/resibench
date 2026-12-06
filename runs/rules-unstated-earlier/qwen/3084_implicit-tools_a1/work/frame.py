import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
TH = 22.90
OX, OY = 4.79, 0.0
C, S = math.cos(math.radians(TH)), math.sin(math.radians(TH))

def to_orig(p):
    a, b = p
    return (OX + a*C - b*S, OY + a*S + b*C)

def to_rot(p):
    x, y = p[0]-OX, p[1]-OY
    return (x*C + y*S, -x*S + y*C)

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

OUT = Polygon(DATA['outline'])
CORES = []
for c in DATA['cores']:
    p = c['polygon']
    poly = Polygon(p['exterior'], p['holes']) if isinstance(p, dict) else Polygon(p)
    CORES.append((c['type'], poly))
CORE_U = unary_union([p for _, p in CORES])

def rot_geom(g):
    return affinity.rotate(affinity.translate(g, -OX, -OY), -TH, origin=(0, 0))

OUT_R = rot_geom(OUT)
CORES_R = [(t, rot_geom(p)) for t, p in CORES]
CORE_U_R = rot_geom(CORE_U)

def facade_end(p_prev, p_end, inset=0.08):
    """extend ray p_prev->p_end until it leaves OUT_R, pull back inset"""
    dx, dy = p_end[0]-p_prev[0], p_end[1]-p_prev[1]
    L = math.hypot(dx, dy)
    ux, uy = dx/L, dy/L
    far = (p_prev[0]+ux*60, p_prev[1]+uy*60)
    ray = LineString([p_prev, far])
    inter = ray.intersection(OUT_R.exterior)
    best = None
    pts = []
    if inter.is_empty:
        return p_end
    if inter.geom_type == 'Point':
        pts = [inter]
    elif inter.geom_type == 'MultiPoint':
        pts = list(inter.geoms)
    else:
        for g in getattr(inter, 'geoms', [inter]):
            if g.geom_type == 'Point':
                pts.append(g)
            elif g.geom_type == 'LineString':
                pts += [Point(c) for c in g.coords]
    for q in pts:
        d = (q.x-p_prev[0])*ux + (q.y-p_prev[1])*uy
        if d > 0 and (best is None or d > best):
            best = d
    if best is None:
        return p_end
    d = max(best - inset, L*0.5)
    return (p_prev[0]+ux*d, p_prev[1]+uy*d)
