import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from geom import *
import build as B

D = B.D
comps, assigned, walls_xy, labels_xy, doors_xy, net, unlabeled = D.analyse(verbose=False)
lab_of = {i: labels_xy[j] for j, i in assigned.items()}
ok = True

print('1. every space labelled:', len(lab_of) == len(comps), len(comps), 'spaces,', len(labels_xy), 'labels')
ok &= len(lab_of) == len(comps) and not unlabeled

print('2. no unit space touches a core:')
for i, c in enumerate(comps):
    for k, cp in enumerate(CORES_XY):
        d = c.distance(cp)
        if d < 0.05:
            print('   !!', lab_of.get(i), 'core', k, 'dist %.3f' % d); ok = False
print('   ok' if ok else '   FAIL')

print('3. corridor clear width:')
sp = [i for i, l in lab_of.items() if l[1] == 'corridor' and l[2] is None][0]
cp = comps[sp]
lc = Polygon([to_local([x, y]) for x, y in cp.exterior.coords])
for y in np.arange(10.2, 30.9, 0.25):
    inter = LineString([(0, y), (12, y)]).intersection(lc)
    for g in getattr(inter, 'geoms', [inter]):
        if g.geom_type == 'LineString' and g.length < 1.19:
            print('   !! narrow at Y=%.2f width %.3f' % (y, g.length)); ok = False
print('   min width checked')

print('4. doors: no overlapping openings on the same wall')
bywall = {}
for p, w, k in doors_xy:
    best = None
    for j, (path, t) in enumerate(walls_xy):
        for a, b in zip(path[:-1], path[1:]):
            dd = LineString([a, b]).distance(Point(p))
            if best is None or dd < best[0]:
                best = (dd, j, a, b)
    bywall.setdefault(best[1], []).append((p, w, k, best[2], best[3]))
for j, lst in bywall.items():
    for a in range(len(lst)):
        for b in range(a + 1, len(lst)):
            p1, w1 = lst[a][0], lst[a][1]
            p2, w2 = lst[b][0], lst[b][1]
            if np.linalg.norm(np.array(p1) - np.array(p2)) < (w1 + w2) / 2 + 0.05:
                print('   !! overlap', p1, p2); ok = False
print('   ok')

print('5. room minimum sizes')
mins = {'bedroom': 9.0, 'living': 12.0, 'kitchen': 4.0, 'bathroom': 3.0}
for i, l in lab_of.items():
    m = mins.get(l[1])
    if m and comps[i].area < m:
        print('   !! small', l, comps[i].area); ok = False
print('   ok')

print('6. unit programme + areas')
for u in sorted(net):
    types = [t for _, t, uu in labels_xy if uu == u]
    n = types.count('living') + types.count('bedroom') + 0.5 * types.count('kitchen')
    tgt = data['programme'][u]
    dev = 100 * (net[u] / tgt['net_area'] - 1)
    print('   unit %d: rooms %.1f/%.1f  net %.2f/%d (%+.1f%%)' % (u, n, tgt['rooms'], net[u], tgt['net_area'], dev))
    ok &= (n == tgt['rooms']) and abs(dev) < 8

print('7. json file')
j = json.load(open('/home/agent/work/layout.json'))
print('   keys', sorted(j.keys()), 'walls', len(j['walls']), 'labels', len(j['labels']), 'doors', len(j['doors']))
mx = max(len(str(v).split('.')[-1]) for w in j['walls'] for p in w['path'] for v in p)
print('   max decimals', mx)
print('ALL OK' if ok else 'PROBLEMS')
