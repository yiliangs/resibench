import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'plate_area', data['plate_area'])
print('bounds', outline.bounds)
print('valid', outline.is_valid)
L = outline.exterior.coords[:]
tot = 0
edges = []
for i in range(len(L)-1):
    a, b = L[i], L[i+1]
    dx, dy = b[0]-a[0], b[1]-a[1]
    ln = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 180
    edges.append((a, b, ln, ang))
    tot += ln
print('perimeter', tot)
# main directions: cluster modulo 90
import collections
clusters = []
for a,b,ln,ang in sorted(edges, key=lambda e:-e[2]):
    m = ang % 90
    placed = False
    for c in clusters:
        d = abs(m - c['m'])
        d = min(d, 90-d)
        if d <= 5:
            c['len'] += ln
            c['angs'].append((round(ang,2), round(ln,2)))
            placed = True
            break
    if not placed:
        clusters.append({'m': m, 'len': ln, 'angs': [(round(ang,2), round(ln,2))]})
for c in sorted(clusters, key=lambda c:-c['len']):
    print('dir mod90 %.2f len %.2f (%.1f%%)' % (c['m'], c['len'], 100*c['len']/tot), c['angs'][:12])
print()
print('long edges:')
for a,b,ln,ang in sorted(edges, key=lambda e:-e[2])[:20]:
    print(a,b,round(ln,2), round(ang,2))
print()
for c in data['cores']:
    p = Polygon(c['polygon']) if isinstance(c['polygon'], list) else Polygon(c['polygon']['exterior'], c['polygon']['holes'])
    print(c['type'], round(p.area,2), [round(v,2) for v in p.bounds])
