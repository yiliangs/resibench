import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely.affinity import rotate

data = json.loads(open('input.json').read())
ALPHA = 34.66
def rot(pts):
    a = math.radians(ALPHA)
    c, s = math.cos(a), math.sin(a)
    return [[round(c*x - s*y, 3), round(s*x + c*y, 3)] for x, y in pts]

outline = data['outline']
R = rot(outline)
P = Polygon(R)
print('rotated bounds', P.bounds)
print('rotated outline:')
for p in R: print(p)
for i, core in enumerate(data['cores']):
    poly = core['polygon']
    if isinstance(poly, dict):
        ext = rot(poly['exterior'])
    else:
        ext = rot(poly)
    print('core', i, core['type'], 'area', Polygon(ext).area)
    print(ext)
