import json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

DATA = json.loads(open('/home/agent/work/input.json').read())
OUT = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]

def spaces(facade, walls):
    inner = OUT.buffer(-facade, join_style=2)
    wu = unary_union([LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
                      for w in walls if w['thickness'] > 0])
    cu = unary_union(CORES)
    free = inner.difference(wu).difference(cu)
    polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    return polys, inner, wu

def report(facade, walls, labels):
    polys, inner, wu = spaces(facade, walls)
    used = 0.0
    rows = []
    for lab in labels:
        pt = Point(lab['at'])
        hit = [p for p in polys if p.contains(pt)]
        if not hit:
            rows.append((lab, None, 'NO POLYGON (in wall?)'))
            continue
        p = max(hit, key=lambda q: q.area)
        rows.append((lab, p.area, p.bounds))
        used += p.area
    cov = (used + wu.area + unary_union(CORES).area) / OUT.area
    return rows, cov, polys
