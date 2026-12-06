import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

INPUT = json.loads(open('input.json').read())
outline = Polygon(INPUT['outline'])
print('outline area', outline.area, 'plate', INPUT['plate_area'])

# local frame: rotate by -theta so long edge is horizontal
theta = math.radians(13.0)
u = (math.cos(theta), math.sin(theta))
v = (-math.sin(theta), math.cos(theta))
# origin chosen so bottom-left corner ~ (0,0)
a0, b0 = 3.4, -0.78
O = (a0*u[0]+b0*v[0], a0*u[1]+b0*v[1])
def to_local(p):
    dx, dy = p[0]-O[0], p[1]-O[1]
    return (dx*u[0]+dy*u[1], dx*v[0]+dy*v[1])
def to_global(p):
    return (O[0]+p[0]*u[0]+p[1]*v[0], O[1]+p[0]*u[1]+p[1]*v[1])

ol = Polygon([to_local(p) for p in INPUT['outline']])
print('local outline bounds', ol.bounds, 'area', ol.area)
for c in INPUT['cores']:
    pg = c['polygon']
    if isinstance(pg, dict):
        ext = [to_local(p) for p in pg['exterior']]
        holes = [[to_local(p) for p in h] for h in pg['holes']]
        cp = Polygon(ext, holes)
    else:
        cp = Polygon([to_local(p) for p in pg])
    print(c['type'], 'local bounds', cp.bounds, 'area', cp.area)

facade = 0.3
interior = ol.buffer(-facade)
print('interior area', interior.area, 'bounds', interior.bounds)
core_union = unary_union([ (Polygon([to_local(p) for p in c['polygon']['exterior']],
    [[to_local(p) for p in h] for h in c['polygon']['holes']]) if isinstance(c['polygon'],dict)
    else Polygon([to_local(p) for p in c['polygon']])) for c in INPUT['cores']])
print('core union area', core_union.area)
print('interior minus core', interior.difference(core_union).area)
