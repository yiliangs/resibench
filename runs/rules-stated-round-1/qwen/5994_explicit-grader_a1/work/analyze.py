import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('outline area', outline.area, 'valid', outline.is_valid)
print('bounds', outline.bounds)

# main directions
edges = []
pts = data['outline']
tot = 0
for i in range(len(pts)):
    a = pts[i]; b = pts[(i+1) % len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    edges.append((L, ang, a, b))
    tot += L
print('perimeter', tot)
# cluster angles mod 90 within 5 deg
clusters = []
for L, ang, a, b in edges:
    placed = False
    for c in clusters:
        d = min(abs(ang-c['ang']), 90-abs(ang-c['ang']))
        if d <= 5:
            c['len'] += L; c['edges'].append((L, ang)); placed = True; break
    if not placed:
        clusters.append({'ang': ang, 'len': L, 'edges': [(L, ang)]})
for c in clusters:
    angs = [a for L, a in c['edges']]
    w = sum(L*a for L, a in c['edges'])/c['len']
    print('cluster ang %.2f len %.2f frac %.3f' % (w, c['len'], c['len']/tot))

for i, core in enumerate(data['cores']):
    p = core['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p.get('holes', []))
    else:
        poly = Polygon(p)
    print('core', i, core['type'], 'area', poly.area, 'bounds', poly.bounds, 'centroid', poly.centroid.coords[0])

# print long edges
print('long edges:')
for L, ang, a, b in sorted(edges, reverse=True)[:25]:
    print('  %.2f ang %.2f %s -> %s' % (L, ang, a, b))
