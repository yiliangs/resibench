import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union
import build as B

polys, blocked, inner = B.reconstruct()
# match labels -> rooms
rooms = []
for p in polys:
    for e in B.L:
        if p.contains(Point(e['at'])):
            rooms.append({'poly': p, 'type': e['type'], 'unit': e.get('unit'), 'at': e['at']})
            break

def minrect(p):
    r = p.minimum_rotated_rectangle
    c = list(r.exterior.coords)
    a = math.dist(c[0], c[1]); b = math.dist(c[1], c[2])
    return min(a, b), max(a, b)

def facade_len(p):
    tot = 0.0
    coords = list(p.exterior.coords)
    for i in range(len(coords)-1):
        a, b = np.array(coords[i]), np.array(coords[i+1])
        mid = (a+b)/2
        d = B.OUT_UV.exterior.distance(Point(mid))
        if abs(d - B.FACADE) < 0.06:
            tot += np.linalg.norm(b-a)
    return tot

def daylight_frac(p):
    # facade segments of this room
    segs = []
    coords = list(p.exterior.coords)
    for i in range(len(coords)-1):
        a, b = np.array(coords[i]), np.array(coords[i+1])
        mid = (a+b)/2
        if abs(B.OUT_UV.exterior.distance(Point(mid)) - B.FACADE) < 0.06:
            segs.append((a, b))
    if not segs:
        return 0.0
    minx, miny, maxx, maxy = p.bounds
    step = 0.4
    good = 0; tot = 0
    xs = np.arange(minx+step/2, maxx, step)
    ys = np.arange(miny+step/2, maxy, step)
    for x in xs:
        for y in ys:
            q = Point(x, y)
            if not p.contains(q):
                continue
            tot += 1
            ok = False
            for a, b in segs:
                ls = LineString([a, b])
                cp = ls.interpolate(ls.project(q))
                if q.distance(cp) <= 6.0:
                    sight = LineString([q, cp])
                    if p.covers(sight):
                        ok = True; break
            if ok:
                good += 1
    return good/max(tot, 1)

def min_angle(p):
    worst = 360
    for ring in [p.exterior] + list(p.interiors):
        c = list(ring.coords)
        if c[0] == c[-1]:
            c = c[:-1]
        n = len(c)
        for i in range(n):
            a = np.array(c[(i-1) % n]); b = np.array(c[i]); d = np.array(c[(i+1) % n])
            v1 = a-b; v2 = d-b
            ang = math.degrees(math.atan2(v1[0]*v2[1]-v1[1]*v2[0], v1@v2))
            interior = ang % 360
            worst = min(worst, interior)
    return worst

print('=== per-room checks ===')
units = {}
for r in rooms:
    u = r['unit']; t = r['type']; p = r['poly']
    units.setdefault(u, []).append(r)
    s, l = minrect(p)
    fl = facade_len(p)
    extra = ''
    if t in ('bedroom', 'living'):
        extra = f'facade={fl:.2f} daylight={daylight_frac(p):.2f} angle={min_angle(p):.0f} ratio={s/l:.2f}'
        if p.area < 10: print('  !! SMALL', u, t, p.area)
        if s/l < 0.37: print('  !! PROPORTION', u, t, s/l)
        if fl < 1.0: print('  !! WINDOW', u, t, fl)
        if fl*1.4 < p.area/10: print('  !! GLAZING', u, t, fl, p.area)
        if min_angle(p) < 45: print('  !! ANGLE', u, t, min_angle(p))
    if t == 'kitchen':
        fill = p.area/(s*l)
        extra = f'fill={fill:.2f} ratio={l/s:.2f} angle={min_angle(p):.0f}'
        if p.area < 3.2: print('  !! KITCHEN SMALL', u, p.area)
        if fill < 0.759: print('  !! KITCHEN FILL', u, fill)
        if min_angle(p) < 45: print('  !! KITCHEN ANGLE', u, min_angle(p))
    if t == 'bathroom':
        extra = f'minrect={s:.2f}x{l:.2f}'
        if p.area < 1.2: print('  !! BATH SMALL', u, p.area)
    print(f'u{u} {t:10s} area={p.area:6.2f} {extra}')

print('=== unit-level ===')
for u, rs in sorted(units.items(), key=lambda kv: str(kv[0])):
    if u is None:
        print('public corridor area', round(sum(r['poly'].area for r in rs), 2),
              'share', round(100*sum(r['poly'].area for r in rs)/B.OUT_UV.area, 2), '%')
        continue
    beds = [r for r in rs if r['type'] == 'bedroom']
    livs = [r for r in rs if r['type'] == 'living']
    kits = [r for r in rs if r['type'] == 'kitchen']
    baths = [r for r in rs if r['type'] == 'bathroom']
    stores = [r for r in rs if r['type'] == 'storeroom']
    count = len(beds)+len(livs)+0.5*len(kits)
    net = sum(r['poly'].area for r in rs if r['type'] != 'balcony')
    print(f'unit {u}: rooms={count} net={net:.1f} beds={len(beds)} baths={len(baths)}')
    if baths:
        big = max(baths, key=lambda r: r['poly'].area)
        s, l = minrect(big['poly'])
        print(f'   largest bath minside={s:.2f}', '!!' if s < 1.26 else 'ok')
    if stores and beds:
        sm = min(b['poly'].area for b in beds)
        bg = max(s['poly'].area for s in stores)
        print(f'   store {bg:.2f} vs 0.72*bed {0.72*sm:.2f}', '!!' if bg > 0.72*sm else 'ok')
    if kits and livs:
        if max(k['poly'].area for k in kits) > max(l['poly'].area for l in livs):
            print('   !! KITCHEN > LIVING')
    if len(beds) >= 3 and len(baths) < 2:
        print('   !! NEED 2 BATHS')

print('=== demising distances (0 = touching without wall) ===')
core_union = unary_union([g for _, g in B.CORES_UV])
pub = unary_union([r['poly'] for r in rooms if r['unit'] is None])
for u, rs in units.items():
    if u is None: continue
    up = unary_union([r['poly'] for r in rs])
    for v, rs2 in units.items():
        if v is None or v <= u: continue
        d = up.distance(unary_union([r['poly'] for r in rs2]))
        if d < 0.01: print(f'  !! unit {u} touches unit {v}')
    dc = up.distance(core_union)
    dp = up.distance(pub)
    print(f'unit {u}: dist to core={dc:.3f} to corridor={dp:.3f}', '!!' if dc < 0.01 or dp < 0.01 else 'ok')
