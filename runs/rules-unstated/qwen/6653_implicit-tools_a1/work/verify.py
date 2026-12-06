import json, sys
from collections import defaultdict, deque
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import D, OUT, CORES
from check import load, build, assign, door_ends, region_at

def verify(path='/home/agent/work/layout.json'):
    lay = load(path)
    B = build(lay)
    regs = assign(lay, B)
    F = lay['facade']
    inner = OUT.buffer(-F, join_style=2)
    problems = []

    # ---- labels all land in distinct regions
    seen = {}
    for i, r in enumerate(regs):
        if r['label'] is not None:
            key = id(r['label'])
            seen[key] = i
    if len(seen) != len(lay['labels']):
        problems.append(f"labels not all assigned: {len(seen)}/{len(lay['labels'])}")

    # ---- door clearance + graph
    other_solids = [B['facade_band']] + B['core_solids']
    graph = defaultdict(set)
    nodes = {}
    for i, r in enumerate(regs):
        lb = r['label']
        nodes[i] = (lb['type'], lb.get('unit')) if lb else ('unused', None)
    CORE_NODE = 'core'
    for di, dr in enumerate(lay['doors']):
        de = door_ends(lay, B, dr)
        if de is None:
            problems.append(f"door {di} not in a wall: {dr}")
            continue
        a, b, dirv, t, wl = de
        p = np.array(dr['at'], dtype=float)
        hw = dr['width'] / 2 - 0.002
        n = np.array([-dirv[1], dirv[0]])
        ht = max(t, 0.02) / 2
        rect = Polygon([p - dirv * hw - n * ht, p + dirv * hw - n * ht,
                        p + dirv * hw + n * ht, p - dirv * hw + n * ht])
        own = LineString(wl['path']).buffer(max(t, 0.02) / 2, cap_style=2, join_style=2)
        others = unary_union([s for s in other_solids] +
                             [bb for (w2, bb, ln2) in B['winfo'] if bb is not None and w2 is not wl])
        clash = rect.difference(own).intersection(others)
        if clash.area > 0.004:
            problems.append(f"door {di} ({dr['kind']} {dr['at']}) clashes with other walls: {clash.area:.3f} m2")
        ia, ib = region_at(regs, a), region_at(regs, b)
        ca = any(c.contains(Point(a)) for c in B['core_solids'])
        cb = any(c.contains(Point(b)) for c in B['core_solids'])
        na = CORE_NODE if ca else ia
        nb = CORE_NODE if cb else ib
        if na is None or nb is None:
            problems.append(f"door {di} opens into nothing: {dr}")
            continue
        graph[na].add(nb); graph[nb].add(na)
        if dr['kind'] == 'entrance':
            ua = nodes.get(ia, (None, None))[1] if ia is not None else None
            ub = nodes.get(ib, (None, None))[1] if ib is not None else None
            if not ((ua is None) != (ub is None)):
                problems.append(f"entrance door {di} does not join unit to public: {dr}")

    # ---- open (zero thickness) connections
    for zl in B['zero']:
        for k in range(len(zl.coords) - 1):
            a, b = np.array(zl.coords[k]), np.array(zl.coords[k + 1])
            mid = (a + b) / 2
            d = b - a; d /= np.linalg.norm(d)
            n = np.array([-d[1], d[0]]) * 0.03
            ia, ib = region_at(regs, mid + n), region_at(regs, mid - n)
            if ia is None or ib is None:
                continue
            if nodes[ia][1] != nodes[ib][1]:
                problems.append(f"open connection between different units: {nodes[ia]} {nodes[ib]}")
            graph[ia].add(ib); graph[ib].add(ia)

    # ---- reachability from stair core
    reach = set([CORE_NODE])
    q = deque([CORE_NODE])
    while q:
        x = q.popleft()
        for y in graph[x]:
            if y not in reach:
                reach.add(y); q.append(y)
    for i, r in enumerate(regs):
        if r['label'] is not None and i not in reach:
            problems.append(f"unreachable space: {nodes[i]} area {r['area']:.2f}")

    # ---- daylight for habitable rooms
    strip = inner.boundary.buffer(0.02)
    for i, r in enumerate(regs):
        lb = r['label']
        if lb and lb['type'] in ('living', 'bedroom', 'kitchen'):
            L = r['poly'].boundary.intersection(strip).length / 2
            if L < 0.5:
                problems.append(f"no facade/daylight: {lb} (contact {L:.2f} m)")

    # ---- min sizes
    for i, r in enumerate(regs):
        lb = r['label']
        if not lb:
            continue
        t = lb['type']
        mins = {'living': 16, 'bedroom': 9.5, 'kitchen': 5.5, 'bathroom': 1.6, 'storeroom': 1.0}
        if t in mins and r['area'] < mins[t]:
            problems.append(f"small {t}: {r['area']:.2f}")

    # ---- thickness limits
    if F > 0.45: problems.append('facade too thick')
    for wl in lay['walls']:
        if wl['thickness'] > 0.45: problems.append(f"wall too thick {wl}")

    print('PROBLEMS:' if problems else 'ALL EXTRA CHECKS PASSED')
    for p in problems:
        print('  -', p)
    return problems

if __name__ == '__main__':
    verify(sys.argv[1] if len(sys.argv) > 1 else '/home/agent/work/layout.json')
