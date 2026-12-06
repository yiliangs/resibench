"""Convert a wall layout into rooms and check it."""
import json, math, sys
from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity
from geom import D, OUT, CORES

def load(path='/home/agent/work/layout.json'):
    return json.load(open(path))

def wall_band(wl):
    ln = LineString(wl['path'])
    t = wl['thickness']
    if t <= 0:
        return None, ln
    return ln.buffer(t / 2.0, cap_style=2, join_style=2), ln

def build(lay):
    F = lay['facade']
    inner = OUT.buffer(-F, join_style=2)
    facade_band = OUT.difference(inner)
    solids = [facade_band]
    zero = []
    winfo = []
    for wl in lay['walls']:
        b, ln = wall_band(wl)
        winfo.append((wl, b, ln))
        if b is not None:
            solids.append(b)
    core_solids = [p for _, p in CORES]
    solids += core_solids
    solid = unary_union(solids)
    free = OUT.difference(solid)
    for wl, b, ln in winfo:
        if b is None:
            zero.append(ln)
    lines = [free.boundary] + zero
    merged = unary_union(lines)
    faces = list(polygonize(merged))
    regions = [p for p in faces if free.contains(p.representative_point())]
    return dict(F=F, facade_band=facade_band, solid=solid, free=free,
                regions=regions, winfo=winfo, core_solids=core_solids, zero=zero)

def assign(lay, B):
    regs = []
    for p in B['regions']:
        hit = None
        for lb in lay['labels']:
            if p.contains(Point(lb['at'])):
                hit = lb
                break
        regs.append({'poly': p, 'label': hit, 'area': p.area})
    return regs

def door_ends(lay, B, dr):
    p = np.array(dr['at'], dtype=float)
    best = None
    for wl, b, ln in B['winfo']:
        d = ln.distance(Point(p))
        t = max(wl['thickness'], 0.0)
        if d <= t / 2 + 0.03:
            # local direction
            coords = list(ln.coords)
            seg = None
            for a, c in zip(coords[:-1], coords[1:]):
                ls = LineString([a, c])
                if ls.distance(Point(p)) <= t / 2 + 0.03:
                    seg = (np.array(a), np.array(c))
                    break
            if seg is None:
                continue
            dirv = seg[1] - seg[0]
            dirv /= np.linalg.norm(dirv)
            n = np.array([-dirv[1], dirv[0]])
            off = t / 2 + 0.05
            best = (p + n * off, p - n * off, dirv, t, wl)
            break
    return best

def region_at(regs, q):
    for i, r in enumerate(regs):
        if r['poly'].contains(Point(q)):
            return i
    return None

def check(lay, verbose=True):
    B = build(lay)
    regs = assign(lay, B)
    rep = []
    used = []
    net = defaultdict(float)
    rooms = defaultdict(list)
    unlabeled = []
    for i, r in enumerate(regs):
        lb = r['label']
        if lb is None:
            unlabeled.append(r)
            continue
        used.append(r['poly'])
        typ = lb['type']
        un = lb.get('unit')
        if un is not None and typ != 'balcony':
            net[un] += r['area']
        rooms[un].append((typ, round(r['area'], 2)))
    # connectivity graph
    edges = []
    door_report = []
    for dr in lay['doors']:
        de = door_ends(lay, B, dr)
        if de is None:
            door_report.append((dr, 'NOT IN WALL'))
            continue
        a, b, dirv, t, wl = de
        ia, ib = region_at(regs, a), region_at(regs, b)
        # core adjacency?
        ca = any(c.contains(Point(a)) for c in B['core_solids'])
        cb = any(c.contains(Point(b)) for c in B['core_solids'])
        na = ('core' if ca else (regs[ia]['label'] if ia is not None else None))
        nb = ('core' if cb else (regs[ib]['label'] if ib is not None else None))
        edges.append((ia, ib, ca, cb, dr))
        door_report.append((dr, f"{na} <-> {nb}"))
    # coverage
    covered = unary_union(used + [B['solid']])
    cov = covered.intersection(OUT).area / OUT.area
    unused = OUT.area - covered.intersection(OUT).area
    # demising: unit region touching core solid
    dem = []
    for r in regs:
        lb = r['label']
        if lb is None or lb.get('unit') is None:
            continue
        for t, c in CORES:
            sh = r['poly'].boundary.intersection(c.boundary)
            if sh.length > 0.10:
                dem.append((lb['type'], lb.get('unit'), t, round(sh.length, 2)))
    # zero-thickness separators between different units
    zbad = []
    for i, j, ca, cb, dr in []:
        pass
    for zl in B['zero']:
        # find regions on both sides
        for k in range(len(zl.coords) - 1):
            a, b = np.array(zl.coords[k]), np.array(zl.coords[k + 1])
            mid = (a + b) / 2
            d = b - a
            d /= np.linalg.norm(d)
            n = np.array([-d[1], d[0]]) * 0.03
            ia, ib = region_at(regs, mid + n), region_at(regs, mid - n)
            la = regs[ia]['label'] if ia is not None else None
            lb2 = regs[ib]['label'] if ib is not None else None
            ua = la.get('unit') if la else None
            ub = lb2.get('unit') if lb2 else None
            if ua != ub:
                zbad.append((la, lb2))
    if verbose:
        print(f"plate {OUT.area:.2f}  coverage {cov*100:.2f}%  unused {unused:.2f} m2")
        for un in sorted(net):
            tgt = D['programme'][un]['net_area']
            cnt = sum(1 for t, a in rooms[un] if t in ('living', 'bedroom')) + 0.5 * sum(1 for t, a in rooms[un] if t == 'kitchen')
            print(f"unit {un}: net {net[un]:.2f} (target {tgt}, diff {net[un]-tgt:+.2f})  rooms {cnt} (target {D['programme'][un]['rooms']})")
            print('   ', sorted(rooms[un], key=lambda x: -x[1]))
        print('public:', rooms.get(None))
        print('unlabeled regions:', [(round(r['area'], 2), [round(v, 2) for v in r['poly'].representative_point().coords[0]]) for r in unlabeled])
        print('demising violations:', dem)
        print('zero-wall between units:', zbad)
        print('doors:')
        for dr, s in door_report:
            print('   ', dr['kind'], dr['at'], dr['width'], '->', s)
    return dict(cov=cov, net=dict(net), regs=regs, B=B, edges=edges, rooms=dict(rooms))

if __name__ == '__main__':
    lay = load(sys.argv[1] if len(sys.argv) > 1 else '/home/agent/work/layout.json')
    check(lay)
