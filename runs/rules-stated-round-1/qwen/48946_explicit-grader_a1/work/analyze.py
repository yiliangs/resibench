import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area, 'given', data['plate_area'])

# find dominant direction weighted by edge length
from collections import defaultdict
edges = list(zip(data['outline'], data['outline'][1:] + data['outline'][:1]))
buckets = defaultdict(float)
total = 0
for a, b in edges:
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    total += L
    ang = math.degrees(math.atan2(dy, dx)) % 90
    buckets[round(ang)] += L
for k in sorted(buckets, key=lambda k: -buckets[k])[:8]:
    print('angle mod90', k, 'len', round(buckets[k], 2))
print('perimeter', total)
