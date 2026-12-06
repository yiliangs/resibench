import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

data = json.loads(open('input.json').read())
out = Polygon(data['outline'])
print('area', out.area, 'perim', out.length)

# edge directions
edges = []
pts = data['outline']
for i in range(len(pts)):
    a = pts[i]; b = pts[(i+1) % len(pts)]
    dx = b[0]-a[0]; dy = b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 180
    edges.append((L, ang, a, b))
edges.sort(reverse=True)
for L, ang, a, b in edges[:14]:
    print(round(L,2), round(ang,2), a, b)

# main direction: weight by length modulo 90
from collections import defaultdict
bins = defaultdict(float)
for L, ang, a, b in edges:
    bins[round(ang % 90, 1)] += L
tot = sum(bins.values())
for k in sorted(bins, key=lambda k: -bins[k])[:12]:
    print('bin', k, round(bins[k],2), round(100*bins[k]/tot,1))
