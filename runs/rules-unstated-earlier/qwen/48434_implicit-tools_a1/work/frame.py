import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
PHI = math.radians(43.35)
C, S = math.cos(PHI), math.sin(PHI)

def to_uv(p):
    x, y = p
    return (x*C - y*S, x*S + y*C)

def to_xy(p):
    u, v = p
    return (u*C + v*S, -u*S + v*C)

outline_uv = Polygon([to_uv(p) for p in data['outline']])
print('outline uv bounds', [round(b,3) for b in outline_uv.bounds])
print('OUTLINE (uv):')
for p in [to_uv(p) for p in data['outline']]:
    print(round(p[0],2), round(p[1],2))
print('CORES (uv):')
for c in data['cores']:
    poly = Polygon([to_uv(p) for p in c['polygon']])
    print(c['type'], 'area', round(poly.area,2), 'bounds', [round(b,2) for b in poly.bounds])
    print('  ', [(round(p[0],2), round(p[1],2)) for p in [to_uv(p) for p in c['polygon']]])
