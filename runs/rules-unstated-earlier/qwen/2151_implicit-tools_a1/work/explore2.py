import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
TH = -54.78
def rot(poly):
    return affinity.rotate(poly, TH, origin=(0,0))

outline = rot(Polygon(data['outline']))
print('bounds', [round(v,2) for v in outline.bounds])
print('outline rotated:')
print([[round(x,2), round(y,2)] for x,y in outline.exterior.coords])
for i,c in enumerate(data['cores']):
    p = rot(Polygon(c['polygon']))
    print(i, c['type'], 'bounds', [round(v,2) for v in p.bounds], 'area', round(p.area,2))
    print('   ', [[round(x,2), round(y,2)] for x,y in p.exterior.coords])
