import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
print('outline area', outline.area, 'valid', outline.is_valid)
print('bounds', outline.bounds)

# edge directions weighted by length
edges = []
pts = data['outline']
n = len(pts)
tot = 0
for i in range(n):
    a = pts[i]; b = pts[(i+1)%n]
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 180
    edges.append((a, b, L, ang))
    tot += L
print('perimeter', tot)
# cluster directions mod 90
from collections import defaultdict
buckets = defaultdict(float)
for a,b,L,ang in edges:
    key = round((ang % 90)/5)*5
    buckets[key] += L
for k in sorted(buckets):
    print('dir mod90 ~', k, 'length', round(buckets[k],1), 'frac', round(buckets[k]/tot,3))

# long edges
print('\nLong edges (>3m):')
for a,b,L,ang in edges:
    if L > 3:
        print(f'  ({a[0]:.2f},{a[1]:.2f})->({b[0]:.2f},{b[1]:.2f}) L={L:.2f} ang={ang:.2f}')

# cores
for c in data['cores']:
    p = Polygon(c['polygon'])
    print(c['type'], 'area', round(p.area,2), 'bounds', tuple(round(v,2) for v in p.bounds), 'centroid', tuple(round(v,2) for v in p.centroid.coords[0]))
