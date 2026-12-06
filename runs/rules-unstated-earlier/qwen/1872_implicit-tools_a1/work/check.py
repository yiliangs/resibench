"""Converter-like evaluation of the plan in local coordinates."""
from frame import *
from plan import *
from shapely.geometry import box, LineString, Point, Polygon
from shapely.ops import unary_union
import numpy as np

FACADE = 0.30
D_PROG = D['programme']
MIN_AREA = {'living': 16.0, 'bedroom': 9.0, 'kitchen': 3.0, 'bathroom': 3.0,
            'corridor': 1.5, 'storeroom': 1.0, 'dining': 6.0}

def wall_band(path, th):
    if th <= 0:
        return LineString(path).buffer(2e-4, cap_style=2)
    return LineString(path).buffer(th / 2.0, cap_style=2, join_style=2)

def door_cut(u, v, ori, width, th):
    T = max(th, 0.1) + 0.30
    if ori == 'h':
        return box(u - width / 2, v - T / 2, u + width / 2, v + T / 2)
    return box(u - T / 2, v - width / 2, u + T / 2, v + width / 2)

def split(poly):
    return [g for g in (poly.geoms if poly.geom_type == 'MultiPolygon' else [poly]) if g.area > 1e-9]

def evaluate(P, verbose=True):
    inner = OUTL.buffer(-FACADE, join_style=2)
    coreU = unary_union([l for t, g, l in CORES])
    walls = build_walls(P)
    DR = doors(P)
    LB = labels(P)

    bands = [wall_band(p, t) for p, t in walls]
    wallU = unary_union([b for b, (p, t) in zip(bands, walls) if t > 0])
    zeroU = unary_union([b for b, (p, t) in zip(bands, walls) if t <= 0])

    closed = inner.difference(coreU).difference(wallU)
    rooms = []
    for g in split(closed):
        rooms += split(g.difference(zeroU))

    cuts, ths = [], []
    for (u, v, ori, w, kind) in DR:
        th = 0.0
        pt = Point(u, v)
        for (p, t), b in zip(walls, bands):
            if t > 0 and b.distance(pt) < 0.06:
                th = max(th, t)
        ths.append(th)
        cuts.append(door_cut(u, v, ori, w, th))
    opened = inner.difference(coreU).difference(wallU.difference(unary_union(cuts)))

    # label assignment
    assigned, problems = {}, []
    for i, r in enumerate(rooms):
        hits = [j for j, (u, v, un, ty) in enumerate(LB) if r.contains(Point(u, v))]
        if len(hits) == 1:
            assigned[i] = hits[0]
        else:
            problems.append(('unlabeled' if not hits else 'multi-label', i, round(r.area, 3),
                             tuple(round(c, 2) for c in r.representative_point().coords[0])))
    usedlabels = set(assigned.values())
    for j, (u, v, un, ty) in enumerate(LB):
        if j not in usedlabels:
            problems.append(('label-not-in-room', j, (u, v), ty))

    # door graph
    def room_at(pt):
        for i, r in enumerate(rooms):
            if r.contains(pt):
                return i
        return None

    edges = []
    for (u, v, ori, w, kind), th in zip(DR, ths):
        d = th / 2 + 0.04
        if ori == 'h':
            p1, p2 = Point(u, v - d), Point(u, v + d)
        else:
            p1, p2 = Point(u - d, v), Point(u + d, v)
        a, b = room_at(p1), room_at(p2)
        ca = [k for k, (t, g, l) in enumerate(CORES) if l.contains(p1)]
        cb = [k for k, (t, g, l) in enumerate(CORES) if l.contains(p2)]
        edges.append((a, b, ca, cb, kind, (u, v)))
        if a is None and not ca:
            problems.append(('door-side-empty', (u, v), 'a'))
        if b is None and not cb:
            problems.append(('door-side-empty', (u, v), 'b'))
        if a is not None and b is not None and a == b:
            problems.append(('door-self-loop', (u, v)))

    # access: union-find over rooms via room doors
    parent = list(range(len(rooms)))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry: parent[rx] = ry
    for a, b, ca, cb, kind, uv in edges:
        if a is not None and b is not None:
            union(a, b)
    # open-plan (zero thickness) separators also connect spaces
    for (p, t) in walls:
        if t > 0:
            continue
        ls = LineString(p)
        n = max(2, int(ls.length / 0.25))
        for k in range(n + 1):
            pt = ls.interpolate(k / n, normalized=True)
            x, y = pt.x, pt.y
            dx, dy = (p[1][0] - p[0][0]), (p[1][1] - p[0][1])
            nn = (dx * dx + dy * dy) ** 0.5
            nx, ny = -dy / nn * 0.01, dx / nn * 0.01
            a, b = room_at(Point(x + nx, y + ny)), room_at(Point(x - nx, y - ny))
            if a is not None and b is not None:
                union(a, b)
    # entrance reachability per unit
    ent = {}
    for a, b, ca, cb, kind, uv in edges:
        if kind != 'entrance':
            continue
        r = a if a is not None else b
        coreside = cb if a is not None else ca
        un = LB[assigned[r]][2] if r in assigned else None
        ent.setdefault(un, []).append((r, coreside, uv))
    for un in range(6):
        if un not in ent:
            problems.append(('no-entrance', un))
        else:
            root = find(ent[un][0][0])
            for i, r in enumerate(rooms):
                if i in assigned and LB[assigned[i]][2] == un and find(i) != root:
                    problems.append(('room-unreachable', un, LB[assigned[i]][3],
                                     tuple(round(c, 2) for c in r.representative_point().coords[0])))
            if not any(coreside for _, coreside, _ in ent[un]):
                problems.append(('entrance-not-to-core', un))

    nets = {}
    for i, r in enumerate(rooms):
        if i in assigned:
            u, v, un, ty = LB[assigned[i]]
            nets[un] = nets.get(un, 0) + r.area

    if verbose:
        print('rooms %d  labels %d  problems %d' % (len(rooms), len(LB), len(problems)))
        for i, r in enumerate(rooms):
            if i in assigned:
                u, v, un, ty = LB[assigned[i]]
                flag = '' if r.area >= MIN_AREA[ty] else '  << SMALL'
                print('  u%d %-10s %7.2f%s' % (un, ty, r.area, flag))
        print('--- net ---')
        for k in sorted(nets):
            tgt = D_PROG[k]['net_area']
            print('  unit %d %6.2f / %d  (%+.1f%%)' % (k, nets[k], tgt, 100 * (nets[k] / tgt - 1)))
        print('  sum %.2f / %d' % (sum(nets.values()), sum(p['net_area'] for p in D_PROG)))
        lab = sum(r.area for i, r in enumerate(rooms) if i in assigned)
        print('  labeled %.2f  closed-free %.2f  inner %.2f  walls %.2f' % (lab, closed.area, inner.area, wallU.area))
        for idx, (t, g, l) in enumerate(CORES):
            c = closed.intersection(l)
            if c.length > 0.02 or c.area > 0.001:
                print('  CORE %d (%s) exposed len %.2f' % (idx, t, c.length))
        for p in problems:
            print('  PROBLEM', p)
    return dict(rooms=rooms, assigned=assigned, nets=nets, problems=problems,
                inner=inner, coreU=coreU, wallU=wallU, closed=closed, walls=walls, edges=edges)

if __name__ == '__main__':
    import sys
    P = dict(P)
    if len(sys.argv) > 4:
        P['b1'], P['vB'], P['b2'], P['vC'] = [float(x) for x in sys.argv[1:5]]
    evaluate(P)
