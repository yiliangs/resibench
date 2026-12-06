import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, MultiPolygon, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p['holes'])
    return Polygon(p)

CORES = [(c['type'], core_poly(c)) for c in D['cores']]

def edges(poly):
    r = list(poly.exterior.coords)
    out = []
    for a, b in zip(r[:-1], r[1:]):
        L = math.dist(a, b)
        ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
        out.append((round(L,2), round(ang,2), a, b))
    return out

if __name__ == '__main__':
    print('area', OUT.area, 'bounds', OUT.bounds, 'valid', OUT.is_valid)
    for L, ang, a, b in sorted(edges(OUT), key=lambda e: -e[0]):
        print(f'len {L:6.2f} ang {ang:7.2f}  {a} -> {b}')
    print()
    for t, p in CORES:
        print(t, round(p.area,2), p.bounds)
        if p.interiors:
            print('  hole area', round(Polygon(p.interiors[0]).area,2))
    print('core total', round(sum(p.area for _, p in CORES),2))
    print('union cores', round(unary_union([p for _,p in CORES]).area,2))
