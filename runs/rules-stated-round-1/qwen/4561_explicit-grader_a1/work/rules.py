import json, math
from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from frame import DATA, OUT, CORES, to_local
import check as C

def mrr(s):
    r = s.minimum_rotated_rectangle
    c = list(r.exterior.coords)
    a = np.linalg.norm(np.array(c[1])-np.array(c[0]))
    b = np.linalg.norm(np.array(c[2])-np.array(c[1]))
    return min(a, b), max(a, b), r

byunit = defaultdict(list)
for lb, s in C.rooms:
    if lb.get('unit') is not None:
        byunit[lb['unit']].append((lb['type'], s))

print('--- proportions / sizes ---')
for u in sorted(byunit):
    beds = [s for t, s in byunit[u] if t == 'bedroom']
    livs = [s for t, s in byunit[u] if t == 'living']
    kits = [s for t, s in byunit[u] if t == 'kitchen']
    baths = [s for t, s in byunit[u] if t == 'bathroom']
    stores = [s for t, s in byunit[u] if t == 'storeroom']
    for t, s in byunit[u]:
        if t in ('bedroom', 'living'):
            sh, lo, r = mrr(s)
            ok = sh >= 0.37*lo
            print(u, t, 'area %.2f' % s.area, 'mrr %.2f x %.2f ratio %.3f' % (sh, lo, sh/lo), 'OK' if ok and s.area >= 10 else 'FAIL')
    for s in kits:
        sh, lo, r = mrr(s)
        print(u, 'kitchen area %.2f fill %.3f mrr %.2f x %.2f ratio %.2f' % (s.area, s.area/r.area, sh, lo, lo/sh))
    if baths:
        big = max(baths, key=lambda s: s.area)
        sh, lo, r = mrr(big)
        print(u, 'largest bath %.2f short %.2f' % (big.area, sh), 'OK' if sh >= 1.26 else 'FAIL')
        for s in baths:
            if s.area < 1.2: print(u, 'BATH TOO SMALL', s.area)
    if stores and beds:
        print(u, 'store %.2f vs 0.72*minbed %.2f' % (max(s.area for s in stores), 0.72*min(s.area for s in beds)))
    if kits and livs:
        if max(s.area for s in kits) > max(s.area for s in livs): print(u, 'KITCHEN>LIVING FAIL')

print('--- facade / glazing / daylight ---')
# facade = room edges on outline (within facade thickness) or along own-unit balcony
balc = {}
for u in byunit:
    bl=[s for t,s in byunit[u] if t=='balcony']
    balc[u]=unary_union(bl) if bl else None
outline_b = OUT.boundary
for u in sorted(byunit):
    for t, s in byunit[u]:
        if t not in ('bedroom', 'living'): continue
        # sample boundary
        b = s.boundary
        n = 4000
        pts = [b.interpolate(i/n, normalized=True) for i in range(n)]
        fac = 0.0
        seglen = b.length/n
        bal = balc.get(u)
        for p in pts:
            if outline_b.distance(p) <= 0.32:
                fac += seglen
            elif bal is not None and bal.boundary.distance(p) <= 0.14 and not bal.contains(p):
                fac += seglen
        need = s.area/10/1.4
        # daylight: fraction within 6m of facade with LOS
        # approximate facade sample points
        fpts = [p for p in pts if outline_b.distance(p) <= 0.32 or (bal is not None and bal.boundary.distance(p) <= 0.14 and not bal.contains(p))]
        fpts = fpts[::8]
        import shapely
        minx, miny, maxx, maxy = s.bounds
        grid = 0.25
        tot = 0; good = 0
        yy = miny
        while yy < maxy:
            xx = minx
            while xx < maxx:
                p = Point(xx+grid/2, yy+grid/2)
                if s.contains(p):
                    tot += 1
                    for q in fpts:
                        if p.distance(q) <= 6.0 and s.contains(LineString([p, q])):
                            good += 1
                            break
                xx += grid
            yy += grid
        frac = good/tot if tot else 0
        print(u, t, 'area %.1f facade %.2f need %.2f' % (s.area, fac, need),
              'GLAZING', 'OK' if fac >= need else 'FAIL', 'daylight %.2f' % frac, 'OK' if frac >= 0.5 else 'FAIL')
