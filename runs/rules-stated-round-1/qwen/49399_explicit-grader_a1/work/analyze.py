import json, math
from shapely.geometry import Polygon

data = json.loads(open('input.json').read())
outline = Polygon(data['outline'])
print('area', outline.area)

# find main direction: longest edges
pts = data['outline']
edges = []
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1) % len(pts)]
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 180
    edges.append((L, ang, a, b))
edges.sort(reverse=True)
tot = sum(e[0] for e in edges)
print('perimeter', tot)
for L, ang, a, b in edges[:15]:
    print(round(L,2), round(ang,2), a, b)

# histogram of directions mod 90 weighted by length
from collections import defaultdict
hist = defaultdict(float)
for L, ang, a, b in edges:
    hist[round(ang % 90)] += L
for k in sorted(hist, key=lambda k: -hist[k])[:10]:
    print('dir mod90', k, round(hist[k],1))
