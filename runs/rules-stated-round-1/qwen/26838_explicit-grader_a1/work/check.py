import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import build as B

walls_xy, free, free_d, wb, facade = B.build(B.WALLS_UV, B.DOORS_UV)
spaces = B.comps(free)
lab = [(B.xy(p), t, u) for p, t, u in B.LABELS_UV]
info = []
for s in spaces:
    hits = [(t, u) for q, t, u in lab if s.contains(Point(q))]
    if not hits:
        continue
    t, u = hits[0]
    info.append((t, u, s))

O = B.O
FAC = B.FAC
print('--- rooms ---')
net = {0: 0.0, 1: 0.0}
for t, u, s in sorted(info, key=lambda r: (str(r[1]), r[0])):
    r = s.minimum_rotated_rectangle
    xs = list(r.exterior.coords)
    sides = sorted([math.dist(xs[i], xs[i+1]) for i in range(4)])
    short, long = sides[0], sides[2]
    fill = s.area / r.area
    # facade length: boundary parts at distance ~FAC from outline boundary
    ob = O.boundary
    fl = 0.0
    coords = list(s.exterior.coords)
    for i in range(len(coords)-1):
        a, b = coords[i], coords[i+1]
        L = math.dist(a, b)
        if L < 0.05:
            continue
        mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        d = ob.distance(Point(mid))
        if abs(d - FAC) < 0.03:
            fl += L
    print(f'u{u} {t:10s} area={s.area:6.2f} prop={short/long:.3f} fill={fill:.3f} facade={fl:5.2f} glaz_ok={fl*1.4 >= s.area/10}')
    if u is not None and t != 'balcony':
        net[u] += s.area
print('net', {k: round(v, 2) for k, v in net.items()})

# alignment
edges = []
pts = json.loads(open('input.json').read())['outline']
tot = 0.0
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1) % len(pts)]
    tot += math.dist(a, b)
mains = []
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1) % len(pts)]
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    L = math.dist(a, b)
    grp = sum(math.dist(pts[j], pts[(j+1) % len(pts)]) for j in range(len(pts))
              if min(abs((math.degrees(math.atan2(pts[(j+1)%len(pts)][1]-pts[j][1], pts[(j+1)%len(pts)][0]-pts[j][0])) % 90) - ang),
                     90-abs((math.degrees(math.atan2(pts[(j+1)%len(pts)][1]-pts[j][1], pts[(j+1)%len(pts)][0]-pts[j][0])) % 90) - ang)) <= 5)
    if grp >= 0.10*tot:
        mains.append(ang)
print('main dirs mod90', sorted(set(round(m,1) for m in mains)))
aligned = 0.0
total_len = 0.0
for t, u, s in info:
    if u is None:
        continue
    coords = list(s.exterior.coords)
    for i in range(len(coords)-1):
        a, b = coords[i], coords[i+1]
        L = math.dist(a, b)
        if L <= 0.5:
            continue
        total_len += L
        ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
        ok = any(min(abs(ang-m), 90-abs(ang-m)) <= 2 for m in mains)
        if ok:
            aligned += L
print('aligned fraction', round(aligned/total_len, 4))

# corridor share
corr = sum(s.area for t, u, s in info if u is None)
print('public corridor', round(corr, 2), 'share', round(corr/O.area, 4))
cov = free.area + facade.area + wb.area + unary_union(B.CORES).area
print('coverage (union approx)', round(min(cov, O.area)/O.area, 4))
union = unary_union([free, facade, wb] + B.CORES)
print('coverage exact', round(union.intersection(O).area/O.area, 4))
