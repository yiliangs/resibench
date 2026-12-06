import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

data = json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(data['outline'])
print('plate area', outline.area, 'given', data['plate_area'])
print('bounds', outline.bounds)

# main direction analysis
import collections
edges = list(data['outline'])
n = len(edges)
tot = 0
angs = []
for i in range(n):
    x1,y1 = edges[i]; x2,y2 = edges[(i+1)%n]
    L = math.hypot(x2-x1,y2-y1)
    a = math.degrees(math.atan2(y2-y1,x2-x1)) % 90
    angs.append((a,L))
    tot += L
print('perimeter', tot)
# cluster around 35
for target in [34.8, 35.0, 35.2]:
    s = sum(L for a,L in angs if min(abs(a-target), 90-abs(a-target)) < 5)
    print('cluster', target, s/tot)

th = math.radians(35.0)
c,s = math.cos(th), math.sin(th)
def uv(p):
    x,y = p
    return (round(x*c+y*s,3), round(-x*s+y*c,3))
print('OUTLINE in uv:')
for p in data['outline']:
    print(uv(p))
print('CORES in uv:')
for core in data['cores']:
    poly = core['polygon']
    if isinstance(poly, dict):
        print(core['type'], 'ext', [uv(p) for p in poly['exterior']])
        for h in poly['holes']:
            print('  hole', [uv(p) for p in h])
    else:
        print(core['type'], [uv(p) for p in poly])
