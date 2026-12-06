import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
cores = [Polygon(c['polygon']) for c in DATA['cores']]

# building slope from bottom edge
m = (0.53-1.52)/(21.24-7.72)
alpha = math.atan(-m)  # rotate CCW by alpha to level
deg = math.degrees(alpha)
print('slope', m, 'angle deg', deg)

def rot(g):
    return affinity.rotate(g, deg, origin=(0,0))

o = rot(outline)
print('rotated outline bounds', o.bounds)
for c, cc in zip(DATA['cores'], cores):
    rc = rot(cc)
    print(c['type'], 'area', cc.area, 'rot bounds', rc.bounds)
    print('  rot verts', [(round(x,2), round(y,2)) for x,y in rc.exterior.coords])
print('plate area', outline.area)
facade = 0.3
inner = o.buffer(-facade, join_style=2)
print('inner bounds', inner.bounds, 'inner area', inner.area)
usable = inner.difference(unary_union([rot(c) for c in cores]))
print('usable area', usable.area)
print('rot outline verts:')
print([(round(x,2), round(y,2)) for x,y in o.exterior.coords])
