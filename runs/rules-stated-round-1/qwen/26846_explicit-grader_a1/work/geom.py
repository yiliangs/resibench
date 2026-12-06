import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

DATA = json.loads(open('input.json').read())
OUT = Polygon(DATA['outline'])
TH = math.radians(37.5)
C, S = math.cos(TH), math.sin(TH)

def to_uv(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def to_xy(p):
    u, v = p
    return (u*C - v*S, u*S + v*C)

def poly_uv(poly):
    return Polygon([to_uv(p) for p in poly.exterior.coords])

if __name__ == '__main__':
    print('area', OUT.area, 'plate', DATA['plate_area'])
    ouv = poly_uv(OUT)
    print('outline uv bounds', ouv.bounds)
    for p in DATA['outline']:
        u, v = to_uv(p)
        print(f'{p} -> ({u:.2f}, {v:.2f})')
    for core in DATA['cores']:
        cp = Polygon(core['polygon'])
        print('core area', cp.area)
        print('core uv:', [(round(a,2), round(b,2)) for a,b in (to_uv(p) for p in core['polygon'])])
        print('core uv bounds', poly_uv(cp).bounds)
