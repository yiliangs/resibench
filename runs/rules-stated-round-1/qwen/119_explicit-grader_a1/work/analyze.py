import json, math
from shapely.geometry import Polygon, LineString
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
    a = pts[i]; b = pts[(i+1) % n]
    dx = b[0]-a[0]; dy = b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 180
    edges.append((L, ang, a, b))
    tot += L
print('perimeter', tot)
edges.sort(reverse=True)
for L, ang, a, b in edges[:30]:
    print(f'len {L:7.2f} ang {ang:7.2f}  {a} -> {b}')

# cluster directions mod 90 within 5 deg
clusters = []
for L, ang, a, b in edges:
    placed = False
    for c in clusters:
        d = abs((ang - c['ang'] + 45) % 90 - 45)
        if d < 5:
            c['len'] += L
            placed = True
            break
    if not placed:
        clusters.append({'ang': ang % 90, 'len': L})
clusters.sort(key=lambda c: -c['len'])
for c in clusters:
    print(f"dir {c['ang']:7.2f} total {c['len']:8.2f} share {c['len']/tot*100:5.1f}%")

for core in data['cores']:
    p = Polygon(core['polygon'])
    print(core['type'], 'area', round(p.area,2), 'bounds', tuple(round(v,2) for v in p.bounds))
