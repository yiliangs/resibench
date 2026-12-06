import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])
print('outline area', out.area, 'perimeter', out.length, 'valid', out.is_valid)
print('bounds', out.bounds)

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

cores = [core_poly(c) for c in D['cores']]
for c, p in zip(D['cores'], cores):
    print(c['type'], 'area', round(p.area,2), 'bounds', tuple(round(v,2) for v in p.bounds))
print('total core area', sum(p.area for p in cores))

# edge directions
pts = D['outline']
edges = []
for i in range(len(pts)):
    a = pts[i]; b = pts[(i+1) % len(pts)]
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 180
    edges.append((L, ang, a, b))
total = sum(e[0] for e in edges)
print('total edge length', total)
# cluster mod 90 within 5 deg
def angdiff90(a, b):
    d = abs(a-b) % 90
    return min(d, 90-d)
# greedy: for each edge angle as candidate, sum lengths of edges within 5 deg mod 90
cands = []
for L, ang, a, b in edges:
    if L < 0.5: continue
    s = sum(L2 for L2, ang2, _, _ in edges if angdiff90(ang, ang2) <= 5)
    cands.append((s, ang % 90))
cands.sort(reverse=True)
seen = []
for s, ang in cands:
    if all(angdiff90(ang, a2) > 5 for a2 in seen):
        seen.append(ang)
        print('main dir candidate: angle mod90 = %.2f, length %.2f (%.1f%%)' % (ang, s, 100*s/total))

# long edges list
for L, ang, a, b in sorted(edges, reverse=True)[:20]:
    print('edge L=%.2f ang=%.2f (mod90 %.2f) %s -> %s' % (L, ang, ang%90, a, b))
