import json, math
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.ops import unary_union

S13 = math.sqrt(13.0)
A0 = (3*0.28 - 2*31.0)/S13
B0 = (2*12.16 + 3*21.5)/S13

def to_ab(p):
    x, y = p
    return ((3*x - 2*y)/S13 - A0, (2*x + 3*y)/S13 - B0)

def to_xy(p):
    a, b = p
    a += A0; b += B0
    return ((3*a + 2*b)/S13, (-2*a + 3*b)/S13)

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
print('plate area', outline.area)
facade = 0.3
inner = outline.buffer(-facade, join_style=2)
print('inner area', inner.area)
cores = [Polygon(c['polygon']) for c in inp['cores']]
for i, c in enumerate(cores):
    print('core', i, 'area', c.area, 'ab bounds', [to_ab(p) for p in c.exterior.coords])
free = inner.difference(unary_union(cores))
print('free (interior minus cores)', free.area)

# zone boxes in ab space
def zone(a0, a1, b0, b1):
    pts = [to_xy(p) for p in [(a0,b0),(a1,b0),(a1,b1),(a0,b1)]]
    return Polygon(pts)

zones = {
 'gap1': (0.0, 8.34, 0.0, 11.22),
 'gap2': (10.90, 27.39, 0.0, 11.22),
 'gap3': (29.78, 46.48, 0.0, 13.0),
 'gap4': (48.88, 57.4, 1.8, 13.0),
 'pocket1': (8.34, 10.90, 0.0, 6.10),
 'pocket2': (27.39, 29.78, 0.0, 6.06),
 'pocket3': (46.48, 48.88, 1.8, 7.94),
}
for k,(a0,a1,b0,b1) in zones.items():
    z = zone(a0,a1,b0,b1).intersection(free)
    print(k, round(z.area,2))
