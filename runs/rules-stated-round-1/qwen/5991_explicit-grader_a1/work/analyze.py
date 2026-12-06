import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area, 'perimeter', outline.length)
print('bounds', outline.bounds)

# main directions
edges = []
pts = data['outline']
n = len(pts)
for i in range(n):
    a, b = pts[i], pts[(i+1) % n]
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 90
    edges.append((L, ang, a, b))
total = sum(e[0] for e in edges)
print('total edge len', total)
for L, ang, a, b in sorted(edges, reverse=True)[:25]:
    print(f'len {L:6.2f} ang90 {ang:6.2f}  {a} -> {b}')

# cluster directions within 5 deg mod 90
import itertools
best = []
for L, ang, a, b in edges:
    s = sum(L2 for L2, ang2, _, _ in edges if min(abs(ang2-ang), 90-abs(ang2-ang)) <= 5)
    best.append((s, ang))
best.sort(reverse=True)
seen = []
for s, ang in best:
    if all(min(abs(ang-a2), 90-abs(ang-a2)) > 5 for a2 in seen):
        seen.append(ang)
        print(f'direction cluster ang90={ang:.2f} support={s:.1f} ({100*s/total:.1f}%)')

cores = [Polygon(c['polygon']) for c in data['cores']]
for c, p in zip(data['cores'], cores):
    print(c['type'], 'area', round(p.area,2), 'centroid', p.centroid)
print('core total', sum(p.area for p in cores))

facade = 0.3
inner = outline.buffer(-facade, join_style=2)
print('inner area (facade 0.3)', inner.area)
print('free interior', inner.difference(unary_union(cores)).area)
