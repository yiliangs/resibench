import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])
print('area', out.area, 'bbox', out.bounds)

def core_poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p['holes'])
    return Polygon(p)

cores = [core_poly(c['polygon']) for c in D['cores']]
for c, p in zip(D['cores'], cores):
    print(c['type'], round(p.area,2), p.bounds)

# edge directions weighted
pts = D['outline']
n = len(pts)
segs = []
for i in range(n):
    a, b = pts[i], pts[(i+1)%n]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
    segs.append((L, ang, a, b))
total = sum(s[0] for s in segs)
print('perimeter', total)
# cluster mod 90
for L, ang, a, b in sorted(segs, reverse=True)[:14]:
    print(round(L,2), round(ang,2), round(ang%90,2), a, b)

# find dominant mod-90 direction
best = None
for cand in [s[1]%90 for s in segs]:
    w = sum(L for L,ang,_,_ in segs if min(abs((ang%90)-cand), 90-abs((ang%90)-cand))<=5)
    if best is None or w>best[1]:
        best = (cand, w)
print('main dir mod90', best, 'frac', best[1]/total)
