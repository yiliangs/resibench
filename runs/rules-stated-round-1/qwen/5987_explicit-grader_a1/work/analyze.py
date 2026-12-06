import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'plate', data['plate_area'])
print('bounds', outline.bounds)
print('valid', outline.is_valid)
# edge directions weighted by length, mod 90
edges = []
pts = data['outline']
tot = 0
for i in range(len(pts)):
    a = pts[i]; b = pts[(i+1)%len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    edges.append((L, ang, a, b))
    tot += L
print('total perimeter', tot)
# cluster angles
edges.sort(key=lambda e: -e[0])
for L, ang, a, b in edges:
    if L > 1.0:
        print(f'{L:6.2f}  ang%90={ang:6.2f}  {a} -> {b}')
for c in data['cores']:
    p = Polygon(c['polygon'])
    print(c['type'], 'area', round(p.area,2), 'centroid', p.centroid.coords[0], 'bounds', p.bounds)
