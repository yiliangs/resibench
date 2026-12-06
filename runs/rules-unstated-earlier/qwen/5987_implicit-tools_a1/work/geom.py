import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]

# dominant edge direction weighted by length^2
acc = {}
pts = DATA['outline']
n = len(pts)
best = None
for i in range(n):
    x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
    dx, dy = x2-x1, y2-y1
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 90.0
    if best is None or L > best[0]:
        best = (L, ang, (x1, y1), (x2, y2))
print('longest edge', best)

# cluster angles mod 90 weighted by length
from collections import defaultdict
buckets = defaultdict(float)
for i in range(n):
    x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
    dx, dy = x2-x1, y2-y1
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 90.0
    buckets[round(ang)] += L
print('angle buckets (deg mod 90 -> total length):')
for k in sorted(buckets):
    print(k, round(buckets[k], 2))
