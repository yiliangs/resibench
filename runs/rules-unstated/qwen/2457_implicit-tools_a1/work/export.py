import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from geom import OUTLINE, CORES, R
import build as B

def back(pt):
    v = R.T @ np.array(pt, dtype=float)
    return [round(float(v[0]), 2), round(float(v[1]), 2)]

def evaluate_raw(outline, cores, facade, walls, labels, doors):
    inner = outline.buffer(-facade)
    bands = []
    for p, t in walls:
        if t <= 0:
            continue
        ls = LineString(p)
        closed = np.allclose(p[0], p[-1])
        bands.append(ls.buffer(t/2, join_style=2) if closed else ls.buffer(t/2, cap_style=2, join_style=2))
    band_u = unary_union(bands)
    core_u = unary_union(cores)
    free = inner.difference(band_u.union(core_u))
    zero = [LineString(p) for p, t in walls if t == 0]
    if zero:
        merged = unary_union([free.boundary] + zero)
        faces = [g for g in polygonize(merged) if g.representative_point().within(free)]
    else:
        faces = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    res, unlab = [], []
    for f in faces:
        hit = None
        for lb in labels:
            if f.contains(Point(lb['at'])):
                hit = lb; break
        if hit:
            res.append((hit['type'], hit.get('unit'), f.area, f))
        else:
            unlab.append(f)
    net = {}
    for typ, u, a, f in res:
        if u is not None and typ != 'balcony':
            net[u] = net.get(u, 0) + a
    labelled = sum(a for _, _, a, _ in res)
    unused = sum(f.area for f in unlab)
    cover = (labelled + band_u.area + core_u.area + (outline.area - inner.area)) / outline.area
    return res, unlab, net, cover, band_u, core_u

def main():
    B.evaluate(False)
    walls = [{'path': [back(q) for q in p], 'thickness': t} for p, t in B.WALLS]
    labels = []
    for pt, typ, u in B.LABELS:
        d = {'at': back(pt), 'type': typ}
        if u is not None:
            d['unit'] = u
        labels.append(d)
    doors = [{'at': back(pt), 'width': w, 'kind': k} for pt, w, k in B.DOORS]
    obj = {'facade': B.FAC, 'walls': walls, 'labels': labels, 'doors': doors}
    with open('/home/agent/work/layout.json', 'w') as fh:
        json.dump(obj, fh)
    # re-verify in original frame with rounded coords
    wt = [(w['path'], w['thickness']) for w in walls]
    res, unlab, net, cover, band_u, core_u = evaluate_raw(OUTLINE, CORES, B.FAC, wt, labels, doors)
    print('ORIGINAL-FRAME CHECK')
    print('net', {k: round(v, 2) for k, v in sorted(net.items())})
    print('coverage', round(cover*100, 2), '%  unused', round(sum(f.area for f in unlab), 2))
    print('faces', len(res), 'labelled /', len(unlab), 'unlabelled')
    # door check
    faces = [(t, u, f) for t, u, a, f in res]
    def face_at(pt):
        p = Point(pt)
        for t, u, f in faces:
            if f.contains(p):
                return (t, u)
        return None
    bad = 0
    for d in doors:
        pt = d['at']; w = d['width']
        on = [(i, wl) for i, wl in enumerate(walls) if wl['thickness'] > 0 and LineString(wl['path']).distance(Point(pt)) < 0.02]
        if not on:
            print('  door not on wall', pt); bad += 1; continue
        i, wl = on[0]; path = wl['path']; t = wl['thickness']
        best = min(((LineString([a, b]).distance(Point(pt)), a, b) for a, b in zip(path[:-1], path[1:])), key=lambda z: z[0])
        _, a, b = best
        v = np.array(b) - np.array(a); v = v / np.linalg.norm(v)
        n = np.array([-v[1], v[0]]); off = t/2 + 0.07
        s1 = face_at(np.array(pt) + n*off); s2 = face_at(np.array(pt) - n*off)
        if s1 is None and s2 is None:
            print('  door connects nothing', pt); bad += 1
    print('door problems:', bad)
    # adjacency
    allf = faces + [(None, None, f) for f in unlab]
    prob = 0
    for i in range(len(allf)):
        for j in range(i+1, len(allf)):
            t1, u1, f1 = allf[i]; t2, u2, f2 = allf[j]
            sh = f1.boundary.intersection(f2.boundary)
            if sh.is_empty or sh.length < 0.05:
                continue
            unc = sh.difference(band_u.buffer(1e-6)).difference(core_u.buffer(1e-6))
            if unc.length > 0.05:
                ok = False
                for wl in walls:
                    if wl['thickness'] == 0 and unc.difference(LineString(wl['path']).buffer(1e-6)).length < 0.05:
                        ok = (u1 == u2 and u1 is not None)
                if not ok:
                    prob += 1
                    print('  UNWALLED', t1, u1, t2, u2, round(unc.length, 3))
    print('adjacency problems:', prob)
    for t, u, f in faces:
        if u is None:
            continue
        sh = f.boundary.intersection(core_u.boundary)
        if sh.length > 0.05 and sh.difference(band_u.buffer(1e-6)).length > 0.05:
            print('  CORE TOUCH', t, u)

if __name__ == '__main__':
    main()
