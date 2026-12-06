import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

INPUT = json.loads(open('/home/agent/work/input.json').read())

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

outline = Polygon(INPUT['outline'])
cores = [core_poly(c) for c in INPUT['cores']]
core_union = unary_union(cores)

def wall_band(w):
    ls = LineString(w['path'])
    t = w['thickness']
    if t == 0:
        return ls.buffer(0.0001)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def facade_band(f):
    inner = outline.buffer(-f, join_style=2)
    return outline.difference(inner)

def spaces(walls, facade):
    bands = unary_union([wall_band(w) for w in walls] + [facade_band(facade), core_union])
    free = outline.difference(bands)
    polys = []
    if free.geom_type == 'Polygon':
        polys = [free]
    else:
        polys = list(free.geoms)
    return [p for p in polys if p.area > 0.05]

if __name__ == '__main__':
    print('plate area', outline.area)
    print('perimeter', outline.length)
    for i,c in enumerate(INPUT['cores']):
        print('core', i, c['type'], round(core_poly(c).area,2), core_poly(c).bounds)
    print('core total', round(core_union.area,2))
    fb = facade_band(0.3)
    print('facade band area', round(fb.area,2))
    interior = outline.buffer(-0.3, join_style=2)
    print('interior area', round(interior.area,2))
    usable = interior.difference(core_union)
    print('usable (interior minus cores)', round(usable.area,2))
    print('programme total', sum(u['net_area'] for u in INPUT['programme']))
