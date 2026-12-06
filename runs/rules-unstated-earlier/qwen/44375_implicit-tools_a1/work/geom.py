import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split

DATA = json.load(open('/home/agent/work/input.json'))

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

OUTLINE = poly(DATA['outline'])
CORES = [poly(c['polygon']) for c in DATA['cores']]
CORE_UNION = unary_union(CORES)

def facade_band(t):
    return OUTLINE.difference(OUTLINE.buffer(-t, join_style=2))

def usable(t):
    return OUTLINE.buffer(-t, join_style=2).difference(CORE_UNION)

if __name__ == '__main__':
    print('plate', OUTLINE.area, 'cores', [round(c.area,2) for c in CORES], 'core union', CORE_UNION.area)
    for t in (0.25, 0.3):
        u = usable(t)
        print('facade', t, 'usable', round(u.area,2))
        parts = u.geoms if isinstance(u, MultiPolygon) else [u]
        for p in sorted(parts, key=lambda q:-q.area):
            print('  part area', round(p.area,2), 'bounds', [round(v,2) for v in p.bounds])
