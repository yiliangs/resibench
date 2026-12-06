import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split, polygonize
from shapely import affinity

INPUT = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUTLINE = Polygon(INPUT['outline'])
PLATE = INPUT['plate_area']

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)
CORES = [(c['type'], core_poly(c)) for c in INPUT['cores']]

# rotated design frame: origin (0,2.64), u along west facade, v across
ANG = math.atan2(52.03-2.64, 8.62-0.0)
CU, SU = math.cos(ANG), math.sin(ANG)
OX, OY = 0.0, 2.64
def T(u, v):
    return (OX + CU*u + SU*v, OY + SU*u - CU*v)
def UV(x, y):
    dx, dy = x-OX, y-OY
    return (CU*dx + SU*dy, SU*dx - CU*dy)

def width_at(u):
    # intersect line v from -1..25 at given u with outline, return max v inside
    pts = [T(u, v) for v in [i*0.1 for i in range(-10, 260)]]
    vs = [v for v, p in zip([i*0.1 for i in range(-10,260)], pts) if OUTLINE.contains(Point(p))]
    return (min(vs), max(vs)) if vs else (0,0)

if __name__ == '__main__':
    print('angle deg', math.degrees(ANG))
    for u in [0,5,9,12,15,20,25,30,34,36,40,45,50,52]:
        print(u, [round(w,2) for w in width_at(u)])
    print('plate', OUTLINE.area, PLATE)
    for t,p in CORES:
        cs=[UV(*c) for c in p.exterior.coords]
        print(t, 'u', round(min(c[0] for c in cs),1), round(max(c[0] for c in cs),1),
              'v', round(min(c[1] for c in cs),1), round(max(c[1] for c in cs),1), 'area', round(p.area,2))
