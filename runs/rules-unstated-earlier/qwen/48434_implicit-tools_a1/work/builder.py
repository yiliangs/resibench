import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
PHI = math.radians(43.35)
C, S = math.cos(PHI), math.sin(PHI)
OX, OY = 21.15, 17.59
FAC = 0.3

def to_d(p):
    x, y = p
    return (x*C - y*S + OX, x*S + y*C - OY)

def to_xy(p):
    X, Y = p
    u, v = X - OX, Y + OY
    return (u*C + v*S, -u*S + v*C)

outline = Polygon([to_d(p) for p in data['outline']])
cores = [(c['type'], Polygon([to_d(p) for p in c['polygon']])) for c in data['cores']]
core_u = unary_union([p for _, p in cores])

def wall_poly(path, t):
    if t == 0:
        return None
    return LineString(path).buffer(t/2, cap_style=2, join_style=2)

def build(walls, labels, doors, verbose=True):
    bands = [wall_poly(w['path'], w['thickness']) for w in walls if w['thickness'] > 0]
    band_u = unary_union([b for b in bands if b])
    inner = outline.buffer(-FAC).difference(core_u).difference(band_u)
    spaces = list(inner.geoms) if isinstance(inner, MultiPolygon) else [inner]
    spaces = [s for s in spaces if s.area > 1e-9]
    # assign labels
    assigned = {}
    problems = []
    for lb in labels:
        pt = Point(lb['at'])
        hits = [i for i, s in enumerate(spaces) if s.covers(pt)]
        if len(hits) != 1:
            problems.append(('label', lb, len(hits)))
        else:
            i = hits[0]
            if i in assigned:
                problems.append(('dup-label', lb))
            assigned[i] = lb
    unl = [(i, round(s.area, 3), tuple(round(c,2) for c in s.representative_point().coords[0]))
           for i, s in enumerate(spaces) if i not in assigned]
    unit_areas = {}
    for i, lb in assigned.items():
        if 'unit' in lb:
            unit_areas[lb['unit']] = unit_areas.get(lb['unit'], 0) + spaces[i].area
    if verbose:
        print('spaces:', len(spaces), 'labeled:', len(assigned))
        print('unit net areas:', {k: round(v,2) for k,v in sorted(unit_areas.items())})
        pub = sum(spaces[i].area for i,lb in assigned.items() if 'unit' not in lb)
        print('public corridor area:', round(pub,2))
        if unl: print('UNLABELED:', unl)
        if problems: print('LABEL PROBLEMS:', problems)
    return spaces, assigned, problems, unl, unit_areas

def check_doors(walls, spaces, assigned, doors, verbose=True):
    # map space index -> label
    msgs = []
    adj = {i: set() for i in range(len(spaces))}
    for d in doors:
        pt = Point(d['at'])
        # find wall containing point
        cand = []
        for w in walls:
            ls = LineString(w['path'])
            if ls.distance(pt) < 0.02:
                cand.append(w)
        if not cand:
            msgs.append(('door-not-on-wall', d)); continue
        w = cand[0]
        ls = LineString(w['path'])
        s = ls.project(pt)
        eps = 0.05
        p1 = ls.interpolate(max(0, s-eps)); p2 = ls.interpolate(min(ls.length, s+eps))
        dx, dy = p2.x-p1.x, p2.y-p1.y
        L = math.hypot(dx,dy); dx, dy = dx/L, dy/L
        t = max(w['thickness'], 0.02) + 0.06
        hw = d['width']/2
        cx, cy = pt.x, pt.y
        rect = Polygon([(cx-dx*hw-dy*t/2, cy-dy*hw+dx*t/2),
                        (cx+dx*hw-dy*t/2, cy+dy*hw+dx*t/2),
                        (cx+dx*hw+dy*t/2, cy+dy*hw-dx*t/2),
                        (cx-dx*hw+dy*t/2, cy-dy*hw-dx*t/2)])
        touch = [i for i, sp in enumerate(spaces) if sp.intersection(rect).area > 0.005]
        coretouch = [ty for ty, cp in cores if cp.intersection(rect).area > 0.005]
        if len(touch) + len(coretouch) < 2:
            msgs.append(('door-connects<2', d, touch, coretouch))
        for i in touch:
            for j in touch:
                if i != j: adj[i].add(j)
        if d['kind'] == 'entrance':
            ok = False
            for i in touch:
                lb = assigned.get(i)
                if lb and 'unit' in lb:
                    for j in touch:
                        lb2 = assigned.get(j)
                        if lb2 and 'unit' not in lb2: ok = True
                    if coretouch: ok = True
            if not ok: msgs.append(('entrance-bad', d, touch, coretouch))
    if verbose and msgs:
        print('DOOR PROBLEMS:')
        for m in msgs: print('  ', m)
    return adj, msgs

def connectivity(spaces, assigned, adj):
    # every labeled unit space reachable from an entrance-adjacent public space within unit
    lab = {i: assigned[i] for i in assigned}
    msgs = []
    units = set(lb['unit'] for lb in lab.values() if 'unit' in lb)
    for u in units:
        idxs = [i for i,lb in lab.items() if lb.get('unit') == u]
        # start: spaces adjacent to public corridor space
        pub = [i for i,lb in lab.items() if 'unit' not in lb]
        seeds = [i for i in idxs if any(j in pub for j in adj[i])]
        seen = set(seeds)
        stack = list(seeds)
        while stack:
            i = stack.pop()
            for j in adj[i]:
                if j in idxs and j not in seen:
                    seen.add(j); stack.append(j)
        miss = [lab[i] for i in idxs if i not in seen]
        if miss: msgs.append(('unit-unreachable', u, miss))
    if msgs:
        print('CONNECTIVITY:')
        for m in msgs: print('  ', m)
    return msgs
