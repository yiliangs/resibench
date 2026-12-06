import json, math
import numpy as np
from shapely.geometry import Polygon, shape
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'given', data['plate_area'])
print('bounds', outline.bounds)

# long facade direction from (9.11,43.15) to (45.94,9.61)
p0 = np.array([9.11,43.15]); p1 = np.array([45.94,9.61])
d = (p1-p0)/np.linalg.norm(p1-p0)
n = np.array([-d[1], d[0]])  # left normal
print('d', d, 'n', n)

def to_uv(p):
    v = np.array(p) - p0
    return np.array([v @ d, v @ n])

uv = np.array([to_uv(p) for p in data['outline']])
print('u range', uv[:,0].min(), uv[:,0].max())
print('v range', uv[:,1].min(), uv[:,1].max())

# print outline in uv sorted by u to see structure
pts = sorted([tuple(np.round(to_uv(p),2)) for p in data['outline']])
for u,v in pts:
    print(f'{u:8.2f} {v:8.2f}')

for c in data['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = poly['exterior']
    else:
        ext = poly
    print(c['type'], [tuple(np.round(to_uv(p),2)) for p in ext])
