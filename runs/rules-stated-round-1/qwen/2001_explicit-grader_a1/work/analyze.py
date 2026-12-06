import json, math
from shapely.geometry import Polygon, LineString, MultiPolygon
from shapely.ops import unary_union

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'plate', data['plate_area'])
print('perimeter', outline.length)
cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p['holes'])
    else:
        poly = Polygon(p)
    cores.append((c['type'], poly))
    print(c['type'], round(poly.area,2), poly.bounds)

# main directions: edges weighted by length, mod 90
from collections import defaultdict
edges = list(zip(data['outline'][:-1], data['outline'][1:])) + [(data['outline'][-1], data['outline'][0])]
tot = 0
angs = []
for a,b in edges:
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    if L < 0.01: continue
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    angs.append((ang, L, a, b))
    tot += L
# cluster within 5 deg mod 90
angs.sort()
best = []
for ang,L,a,b in angs:
    s = sum(l for aa,l,_,_ in angs if min(abs(aa-ang), 90-abs(aa-ang)) <= 5)
    best.append((s/tot, ang, L))
best.sort(reverse=True)
seen=[]
for frac, ang, L in best:
    if any(min(abs(ang-x),90-abs(ang-x))<5 for x in seen): continue
    seen.append(ang)
    if frac >= 0.10:
        print('main dir', round(ang,2), 'share', round(frac,3))
print('long edges:')
for ang,L,a,b in sorted(angs,key=lambda t:-t[1])[:15]:
    print(round(L,2), round(ang,2), a, b)
