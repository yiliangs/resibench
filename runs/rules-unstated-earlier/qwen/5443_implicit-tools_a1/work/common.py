import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

S13 = math.sqrt(13.0)
A0 = (3*0.28 - 2*31.0)/S13
B0 = (2*12.16 + 3*21.5)/S13

def to_xy(p):
    a, b = p
    a += A0; b += B0
    return ((3*a + 2*b)/S13, (-2*a + 3*b)/S13)

def to_ab(p):
    x, y = p
    return ((3*x - 2*y)/S13 - A0, (2*x + 3*y)/S13 - B0)

inp = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(inp['outline'])
CORES = [Polygon(c['polygon']) for c in inp['cores']]
FACADE = 0.3

def rect(a0, b0, a1, b1):
    return Polygon([to_xy(p) for p in [(a0,b0),(a1,b0),(a1,b1),(a0,b1)]])

def simulate(walls_ab, labels_ab, doors_ab):
    """walls_ab: list of (path_ab, thickness). labels_ab: (at_ab, type, unit)."""
    inner = OUTLINE.buffer(-FACADE, join_style=2)
    facade_band = OUTLINE.difference(inner)
    wall_polys = []
    zero_lines = []
    for path, t in walls_ab:
        ls = LineString([to_xy(p) for p in path])
        if t <= 0:
            zero_lines.append(ls)
            continue
        wall_polys.append(ls.buffer(t/2, cap_style=2, join_style=2))
    barriers = unary_union([facade_band] + wall_polys + CORES)
    free = inner.difference(barriers)
    if zero_lines:
        free = free.difference(unary_union(zero_lines).buffer(1e-4))
    comps = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    comps = [c for c in comps if c.area > 1e-3]
    results = []
    for at, typ, unit in labels_ab:
        p = Point(to_xy(at))
        hit = [c for c in comps if c.contains(p)]
        if not hit:
            results.append((typ, unit, None, 'NO COMPONENT'))
            continue
        c = hit[0]
        results.append((typ, unit, c.area, c))
    return results, comps, barriers

def unit_net(results, unit):
    return sum(r[2] for r in results if r[1] == unit and r[2] is not None)
