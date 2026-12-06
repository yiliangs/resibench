import json, math, itertools
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import geo, raster, build

LO, LC, F = build.LO, build.LC, build.F
FB = LO.difference(LO.buffer(-F, join_style=2))


def lay():
    return {'facade': F, 'walls': build.W, 'labels': build.L, 'doors': build.D}


def bands(l):
    return [LineString(w['path']).buffer(w['thickness'] / 2, cap_style=2, join_style=2)
            for w in l['walls'] if w['thickness'] > 0]


def slot(d, l):
    p = Point(d['at'])
    for w in l['walls']:
        if w['thickness'] <= 0:
            continue
        ls = LineString(w['path'])
        if ls.distance(p) < w['thickness'] / 2 + 0.02:
            dd = ls.project(p)
            a = ls.interpolate(max(dd - 0.01, 0))
            b = ls.interpolate(min(dd + 0.01, ls.length))
            t = np.array([b.x - a.x, b.y - a.y]); t /= np.linalg.norm(t)
            n = np.array([-t[1], t[0]])
            hw, ext, c = d['width'] / 2, w['thickness'] / 2 + 0.06, np.array([p.x, p.y])
            return Polygon([c + t * hw + n * ext, c - t * hw + n * ext,
                            c - t * hw - n * ext, c + t * hw - n * ext]), w
    return None, None


def pieces(solid):
    f = LO.difference(solid)
    ps = list(f.geoms) if isinstance(f, MultiPolygon) else [f]
    return [p for p in ps if p.area > 0.02]


def base(l):
    return unary_union(bands(l) + [FB] + LC)


def label_of(l, p):
    for x in l['labels']:
        if p.contains(Point(x['at'])):
            return x
    return None


def nm(x):
    return ('u%s:%s' % (x['unit'], x['type'])) if x and 'unit' in x else ('pub:corridor' if x else 'UNLAB')


def run(verbose=True):
    l = lay()
    solid = base(l)
    ps = pieces(solid)
    labs = [label_of(l, p) for p in ps]
    probs = []
    for i, p in enumerate(ps):
        if labs[i] is None:
            probs.append('UNLABELLED %.2f at %s' % (p.area, tuple(round(c, 2) for c in p.representative_point().coords[0])))
    hit = set()
    for i, p in enumerate(ps):
        for j, x in enumerate(l['labels']):
            if p.contains(Point(x['at'])):
                hit.add(j)
    for j, x in enumerate(l['labels']):
        if j not in hit:
            probs.append('LABEL IN WALL/VOID: %s' % x)
    # door adjacency
    dinfo = []
    for d in l['doors']:
        s, w = slot(d, l)
        if s is None:
            probs.append('DOOR NOT ON A WALL: %s' % d)
            dinfo.append((d, None, None))
            continue
        touch = [i for i, p in enumerate(ps) if p.distance(s) < 0.03 and p.intersection(s.buffer(0.02)).area > 0.005]
        if len(touch) != 2:
            probs.append('DOOR %s touches %d spaces %s' % (d['at'], len(touch), [nm(labs[i]) for i in touch]))
        a, b = (labs[touch[0]], labs[touch[1]]) if len(touch) == 2 else (None, None)
        dinfo.append((d, a, b))
        if a and b:
            ua, ub = a.get('unit'), b.get('unit')
            if d['kind'] == 'entrance':
                if not ((ua is None) != (ub is None)):
                    probs.append('ENTRANCE door not unit<->public: %s %s %s' % (d['at'], nm(a), nm(b)))
            else:
                if ua != ub:
                    probs.append('ROOM door crosses units: %s %s %s' % (d['at'], nm(a), nm(b)))
    # areas / rooms
    net, rooms, bal = {}, {}, {}
    for i, p in enumerate(ps):
        x = labs[i]
        if not x or 'unit' not in x:
            continue
        u = x['unit']
        if x['type'] == 'balcony':
            bal[u] = bal.get(u, 0) + p.area
        else:
            net[u] = net.get(u, 0) + p.area
        r = rooms.setdefault(u, {})
        r[x['type']] = r.get(x['type'], 0) + 1
    pub = sum(p.area for i, p in enumerate(ps) if labs[i] and 'unit' not in labs[i])
    if verbose:
        print('--- spaces (%d) ---' % len(ps))
        for i in sorted(range(len(ps)), key=lambda i: nm(labs[i])):
            print('  %-16s %6.2f' % (nm(labs[i]), ps[i].area))
        print('--- units ---')
        for pr in geo.DATA['programme']:
            u = pr['unit_index']; got = net.get(u, 0); r = rooms.get(u, {})
            cnt = r.get('living', 0) + r.get('bedroom', 0) + 0.5 * r.get('kitchen', 0)
            dev = 100 * (got / pr['net_area'] - 1)
            print('  u%d net %6.2f/%3d (%+5.1f%%) rooms %.1f/%.1f balcony %.1f  %s' %
                  (u, got, pr['net_area'], dev, cnt, pr['rooms'], bal.get(u, 0), r))
            if abs(dev) > 8: probs.append('u%d area dev %.1f%%' % (u, dev))
            if abs(cnt - pr['rooms']) > .01: probs.append('u%d rooms %.1f!=%.1f' % (u, cnt, pr['rooms']))
            if r.get('living', 0) != 1: probs.append('u%d living count' % u)
            if r.get('bathroom', 0) < 1: probs.append('u%d no bathroom' % u)
        print('  public corridor %.2f' % pub)
        tot = sum(net.values()) + pub + sum(bal.values())
        print('  accounted %.2f of usable %.2f' % (tot, LO.area - FB.area - unary_union(LC).area + unary_union(LC).intersection(FB).area))
        print('--- doors ---')
        for d, a, b in dinfo:
            print('  %-8s %-16s %-16s %s' % (d['kind'], nm(a), nm(b), d['at']))
    # connectivity with doors open
    s2 = solid
    for d in l['doors']:
        s, _ = slot(d, l)
        if s is not None:
            s2 = s2.difference(s)
    comps = pieces(s2)
    if verbose:
        print('--- components with doors open: %d ---' % len(comps))
        for c in comps:
            inside = [nm(labs[i]) for i, p in enumerate(ps) if c.contains(p.representative_point())]
            print('  %.1f : %s' % (c.area, inside))
    # each unit must reach public corridor
    for u in range(5):
        ok = False
        for c in comps:
            names = [labs[i] for i, p in enumerate(ps) if c.contains(p.representative_point())]
            if any(x and x.get('unit') == u for x in names) and any(x and 'unit' not in x for x in names):
                ok = True
        if not ok:
            probs.append('u%d not connected to public corridor' % u)
    if verbose:
        print('--- PROBLEMS (%d) ---' % len(probs))
        for p in probs:
            print('  ', p)
    return ps, labs, probs


def view(path='/home/agent/work/plan.png', scale=26):
    l = lay(); ps = pieces(base(l)); labs = [label_of(l, p) for p in ps]
    cols = {0: (198, 224, 245), 1: (206, 236, 200), 2: (250, 224, 196),
            3: (236, 210, 236), 4: (206, 232, 232)}
    items = [(LO, (252, 252, 252))]
    for i, p in enumerate(ps):
        x = labs[i]
        c = cols.get(x.get('unit'), (240, 240, 170)) if x else (255, 140, 140)
        if x and x['type'] == 'balcony':
            c = tuple(min(255, v + 25) for v in c)
        items.append((p, c))
    items.append((FB, (60, 60, 60)))
    for b in bands(l):
        items.append((b, (35, 35, 35)))
    for c in LC:
        items.append((c, (150, 150, 150)))
    for d in l['doors']:
        s, _ = slot(d, l)
        if s is not None:
            items.append((s, (225, 40, 40) if d['kind'] == 'entrance' else (40, 110, 235)))
    raster.raster(items, (0, 0, 35, 24), scale=scale, path=path, grid=5)


if __name__ == '__main__':
    run(); view()
