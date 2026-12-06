import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))

# rotated frame: origin at (10.25,0), e_v along bottom edge, e_u up the strip
O = (10.25, 0.0)
dx, dy = 24.91-10.25, 4.64-0.0
L = math.hypot(dx, dy)
EV = (dx/L, dy/L)
EU = (-EV[1], EV[0])

def to_frame(p):
    x, y = p[0]-O[0], p[1]-O[1]
    return (x*EU[0]+y*EU[1], x*EV[0]+y*EV[1])

def to_world(p):
    u, v = p
    return (O[0]+u*EU[0]+v*EV[0], O[1]+u*EU[1]+v*EV[1])

def poly_frame(coords):
    return [to_frame(p) for p in coords]

def make_poly(obj):
    if isinstance(obj, dict):
        ext = obj['exterior']; holes = obj.get('holes', [])
        return Polygon(ext, holes)
    return Polygon(obj)

outline_w = make_poly(DATA['outline'])
outline_f = Polygon(poly_frame(DATA['outline']))
cores_w = [make_poly(c['polygon']) for c in DATA['cores']]
cores_f = [Polygon(poly_frame(c['polygon']['exterior']),
                   [poly_frame(h) for h in c['polygon'].get('holes', [])])
           if isinstance(c['polygon'], dict) else Polygon(poly_frame(c['polygon']))
           for c in DATA['cores']]

if __name__ == '__main__':
    print('outline frame bbox', outline_f.bounds, 'area', outline_f.area)
    for c, cf in zip(DATA['cores'], cores_f):
        print(c['type'], [tuple(round(x,2) for x in p) for p in cf.exterior.coords])
    print('plate area world', outline_w.area)
