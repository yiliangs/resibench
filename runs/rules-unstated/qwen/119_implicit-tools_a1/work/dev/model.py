import json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

D = json.load(open('/home/agent/work/dev/input.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]
CORE_U = unary_union(CORES)
FAC = 0.30

def band(path, t):
    if t <= 0:
        return LineString(path).buffer(1e-7)
    return LineString(path).buffer(t/2.0, cap_style=2, join_style=2)

def faces(walls):
    fb = OUT.difference(OUT.buffer(-FAC))
    obs = unary_union([fb, CORE_U] + [band(w['path'], w['thickness']) for w in walls])
    free = OUT.difference(obs)
    polys = [p for p in polygonize(unary_union([OUT.boundary, free.boundary])) if p.area > 0.05]
    # keep only pieces inside free
    res = []
    for p in polys:
        if free.contains(p.representative_point()):
            res.append(p)
    return res

def unit_of(pt, regions):
    for k, r in regions.items():
        if r.contains(pt):
            return k
    return None
