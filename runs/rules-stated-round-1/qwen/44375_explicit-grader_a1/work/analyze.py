import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
print('outline area', outline.area, 'bounds', outline.bounds)

def topoly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

cores = [topoly(c['polygon']) for c in inp['cores']]
for c, t in zip(cores, [c['type'] for c in inp['cores']]):
    print(t, 'area', round(c.area, 2), 'bounds', tuple(round(v,2) for v in c.bounds))
free = outline.difference(unary_union(cores))
print('free area', round(free.area, 2))
print('free parts:')
for g in (free.geoms if free.geom_type == 'MultiPolygon' else [free]):
    print('  ', round(g.area, 2), tuple(round(v, 2) for v in g.bounds))

# main directions: edge length by angle mod 90
tot = 0
buckets = {}
coords = list(outline.exterior.coords)
edges = []
for a, b in zip(coords[:-1], coords[1:]):
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 90
    edges.append((L, ang, a, b))
    tot += L
print('total outline length', round(tot, 2))
edges.sort(reverse=True)
for L, ang, a, b in edges[:25]:
    print(round(L, 2), round(ang, 2), a, b)
