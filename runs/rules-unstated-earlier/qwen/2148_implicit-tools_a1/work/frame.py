import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
ANG = 40.0

def rot(poly):
    return affinity.rotate(poly, -ANG, origin=(0,0))

def fwd(pts):
    # rotate points by -40 deg
    a = math.radians(-ANG)
    c, s = math.cos(a), math.sin(a)
    return [[round(x*c - y*s, 3), round(x*s + y*c, 3)] for x, y in pts]

def inv(pts):
    a = math.radians(ANG)
    c, s = math.cos(a), math.sin(a)
    return [[round(x*c - y*s, 2), round(x*s + y*c, 2)] for x, y in pts]

outline = Polygon(data['outline'])
ro = rot(outline)
print('rotated bounds', [round(v,3) for v in ro.bounds])
print('rotated outline:')
print(json.dumps([[round(x,2), round(y,2)] for x,y in ro.exterior.coords]))
print()
for i, c in enumerate(data['cores']):
    p = c['polygon']
    poly = Polygon(p) if not isinstance(p, dict) else Polygon(p['exterior'], p.get('holes',[]))
    rp = rot(poly)
    print(i, c['type'], 'area', round(rp.area,2), 'bounds', [round(v,2) for v in rp.bounds])
    print('   ', json.dumps([[round(x,2), round(y,2)] for x,y in rp.exterior.coords]))
