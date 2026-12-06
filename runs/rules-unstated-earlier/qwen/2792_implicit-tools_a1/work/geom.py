import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

INPUT = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUTLINE = INPUT['outline']
CORES = INPUT['cores']
PROG = INPUT['programme']

# building-aligned grid: real = (s + a*t, -b*s + t)
a = 0.1605
b = 0.1606
D = 1 + a*b
def g2r(s, t):
    return (s + a*t, -b*s + t)
def r2g(x, y):
    return ((x - a*y)/D, (y + b*x)/D)
def g2r_poly(pts):
    return [g2r(s,t) for s,t in pts]

outline_real = Polygon(OUTLINE)
outline_grid = Polygon([r2g(x,y) for x,y in OUTLINE])

def core_grid(c):
    p = c['polygon']
    if isinstance(p, dict):
        ext = [r2g(x,y) for x,y in p['exterior']]
        holes = [[r2g(x,y) for x,y in h] for h in p.get('holes',[])]
        return Polygon(ext, holes)
    return Polygon([r2g(x,y) for x,y in p])

if __name__ == '__main__':
    print('plate area real', outline_real.area, 'grid', outline_grid.area, 'factor', D)
    print('outline grid bounds', outline_grid.bounds)
    for c in CORES:
        g = core_grid(c)
        print(c['type'], 'grid bounds', tuple(round(v,3) for v in g.bounds), 'area', round(g.area*D,2))
    # left/right edge s as function of t sample
    print('--- outline vertices in grid (s,t) ---')
    for x,y in OUTLINE:
        s,t = r2g(x,y)
        print(round(s,3), round(t,3))
