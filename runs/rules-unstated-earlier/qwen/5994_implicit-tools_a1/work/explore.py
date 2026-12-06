import math, json
import geom
from shapely.geometry import Polygon

def rot(p, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(round(x*c + y*s, 2), round(-x*s + y*c, 2)) for x, y in p]

def inv(p, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(round(x*c - y*s, 2), round(x*s + y*c, 2)) for x, y in p]

A1, A2 = 26.4, 21.4
print('=== outline in lower frame (26.4 deg) ===')
print(rot(geom.INP['outline'], A1))
print('=== outline in upper frame (21.4 deg) ===')
print(rot(geom.INP['outline'], A2))
for i, c in enumerate(geom.INP['cores']):
    p = geom.INP['cores'][i]['polygon']
    if isinstance(p, dict):
        e = rot(p['exterior'], A1 if i < 2 else A2)
        h = [rot(hh, A1 if i < 2 else A2) for hh in p['holes']]
        print(f'core {i} ({geom.INP["cores"][i]["type"]}) frame{"1" if i<2 else "2"} ext={e} holes={h}')
    else:
        print(f'core {i} ({geom.INP["cores"][i]["type"]}) frame{"1" if i<2 else "2"} ext={rot(p, A1 if i<2 else A2)}')
