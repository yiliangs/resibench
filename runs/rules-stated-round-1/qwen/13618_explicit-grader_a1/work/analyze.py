import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity

inp = json.load(open('input.json'))
outline = Polygon(inp['outline'])
print('area', outline.area, 'perimeter', outline.length)

# edge angle histogram weighted by length, modulo 90
pts = inp['outline']
edges = []
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1) % len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    edges.append((L, ang, a, b))
edges.sort(reverse=True)
for L, ang, a, b in edges[:25]:
    print(f'{L:6.2f} {ang:7.2f} {a} -> {b}')

# cluster modulo 90 within 5 deg
total = sum(e[0] for e in edges)
best = None
for L0, ang0, _, _ in edges:
    s = sum(L for L, ang, _, _ in edges if min(abs(ang-ang0), 90-abs(ang-ang0)) <= 5)
    if best is None or s > best[0]:
        best = (s, ang0)
print('main dir candidate', best, 'share', best[0]/total)

# weighted mean of cluster
ang0 = best[1]
cluster = [(L, ang) for L, ang, _, _ in edges if min(abs(ang-ang0), 90-abs(ang-ang0)) <= 5]
# unwrap
vals = []
for L, ang in cluster:
    d = ang - ang0
    if d > 45: d -= 90
    if d < -45: d += 90
    vals.append((L, ang0 + d))
main = sum(L*a for L, a in vals)/sum(L for L, a in vals)
print('weighted main angle (mod 90):', main)

theta = main
rot = affinity.rotate(outline, -theta, origin=(0,0))
print('rotated bounds', rot.bounds)
rp = [(round(x,2), round(y,2)) for x,y in affinity.rotate(LineString(inp['outline']), -theta, origin=(0,0)).coords]
print('rotated outline:', rp)
for c in inp['cores']:
    cp = Polygon(c['polygon'])
    rcp = affinity.rotate(cp, -theta, origin=(0,0))
    print(c['type'], 'area', round(cp.area,2), 'rot bounds', [round(v,2) for v in rcp.bounds])
    print('  rot pts', [(round(x,2),round(y,2)) for x,y in rcp.exterior.coords])
