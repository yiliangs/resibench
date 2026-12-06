import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

INPUT = json.loads(open('/home/agent/work/input.json').read())
OUTLINE = Polygon(INPUT['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in INPUT['cores']]

def rot_frame(origin, deg):
    o = origin
    a = math.radians(deg)
    u = (math.cos(a), math.sin(a))
    v = (-math.sin(a), math.cos(a))
    def to_world(p):
        return (o[0] + p[0]*u[0] + p[1]*v[0], o[1] + p[0]*u[1] + p[1]*v[1])
    def to_local(p):
        dx, dy = p[0]-o[0], p[1]-o[1]
        return (dx*u[0]+dy*u[1], dx*v[0]+dy*v[1])
    return to_world, to_local

if __name__ == '__main__':
    print('plate area', OUTLINE.area, 'given', INPUT['plate_area'])
    print('perimeter', OUTLINE.length)
    for i, c in enumerate(CORES):
        print('core', i, INPUT['cores'][i]['type'], round(c.area,2), c.bounds)
    print('cores total', round(sum(c.area for c in CORES),2))
    # right wing frame
    tw, tl = rot_frame((19.08,19.65), -11.5)
    print('--- right wing local coords (u along wing, v toward south) ---')
    # note v = (-sin,cos) of -11.5 = (0.199,0.98) points UP; we want down so use v negative
    for p in INPUT['outline']:
        l = tl(p)
        print(p, '->', (round(l[0],2), round(-l[1],2)))
