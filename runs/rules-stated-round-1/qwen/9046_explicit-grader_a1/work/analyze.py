import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity
from collections import defaultdict

d = json.load(open('/home/agent/work/input.json'))
pts = d['outline']
poly = Polygon(pts)
print('area', poly.area, 'valid', poly.is_valid, 'bounds', poly.bounds)

# edge direction histogram mod 90
edges = list(zip(pts, pts[1:] + pts[:1]))
hist = defaultdict(float)
total = 0
for a, b in edges:
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    hist[round(ang, 1)] += L
    total += L
print('total perimeter', total)
for ang, L in sorted(hist.items(), key=lambda kv: -kv[1])[:12]:
    print(f'angle {ang}: {L:.2f} ({100*L/total:.1f}%)')
