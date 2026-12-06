import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from geom import D, OUT, L, G, CORES, CORES_L

def wall_poly(path, t):
    if t <= 0:
        return None
    return LineString(path).buffer(t/2.0, cap_style=2, join_style=2)

def build_free(layout, facade=None):
    f = layout['facade'] if facade is None else facade
    band = OUT.difference(OUT.buffer(-f, join_style=2))
    ws = []
    zero = []
    for w in layout['walls']:
        p = wall_poly(w['path'], w['thickness'])
        if p is None:
            zero.append(LineString(w['path']))
        else:
            ws.append(p)
    solid = unary_union([band] + ws + CORES)
    free = OUT.difference(solid)
    parts = list(free.geoms) if hasattr(free, 'geoms') else [free]
    # split by zero-thickness lines
    out = []
    for p in parts:
        cur = [p]
        for ln in zero:
            nxt = []
            for q in cur:
                if q.intersects(ln):
                    try:
                        r = split(q, ln)
                        nxt.extend(list(r.geoms))
                    except Exception:
                        nxt.append(q)
                else:
                    nxt.append(q)
            cur = nxt
        out.extend(cur)
    return [p for p in out if p.area > 1e-6], solid, band

def analyse(layout, verbose=True):
    rooms, solid, band = build_free(layout)
    labels = layout['labels']
    assigned = {}
    problems = []
    for lb in labels:
        pt = Point(lb['at'])
        hit = [i for i, r in enumerate(rooms) if r.contains(pt)]
        if len(hit) == 0:
            problems.append(('label in wall/none', lb))
        elif len(hit) > 1:
            problems.append(('label ambiguous', lb))
        else:
            i = hit[0]
            if i in assigned:
                problems.append(('two labels same space', lb, assigned[i]))
            assigned[i] = lb
    unlab = [(i, round(r.area, 3), [round(x,2) for x in L(r.representative_point().coords[0])])
             for i, r in enumerate(rooms) if i not in assigned]
    nets = {}
    for i, lb in assigned.items():
        if lb['type'] == 'balcony' or 'unit' not in lb:
            continue
        nets.setdefault(lb['unit'], []).append((lb['type'], round(rooms[i].area, 2)))
    tot = {u: round(sum(a for _, a in v), 2) for u, v in nets.items()}
    if verbose:
        print('rooms:', len(rooms), ' labels:', len(labels))
        print('problems:', problems)
        print('unlabelled spaces:', unlab)
        for u in sorted(tot):
            tgt = D['programme'][u]['net_area']
            print(f'unit {u}: net {tot[u]:7.2f}  target {tgt}  diff {tot[u]-tgt:+.2f} ({100*(tot[u]-tgt)/tgt:+.1f}%)')
            print('   ', sorted(nets[u], key=lambda x: -x[1]))
        print('total net', round(sum(tot.values()), 2), 'target', sum(p['net_area'] for p in D['programme']))
    return rooms, assigned, tot, problems, unlab

def door_rect(d, layout):
    pt = Point(d['at'])
    on = None
    for i, w in enumerate(layout['walls']):
        ln = LineString(w['path'])
        if ln.distance(pt) < 0.03:
            on = i
            break
    if on is None:
        return None, None
    w = layout['walls'][on]
    ln = LineString(w['path'])
    pr = ln.project(pt)
    p0 = ln.interpolate(max(0, pr-0.02)); p1 = ln.interpolate(min(ln.length, pr+0.02))
    dx, dy = p1.x-p0.x, p1.y-p0.y
    n = math.hypot(dx, dy)
    if n == 0:
        return None, on
    dx, dy = dx/n, dy/n
    t = w['thickness'] + 0.08
    hw = d['width']/2
    cx, cy = pt.x, pt.y
    rect = Polygon([(cx-dx*hw-dy*t/2, cy-dy*hw+dx*t/2),
                    (cx+dx*hw-dy*t/2, cy+dy*hw+dx*t/2),
                    (cx+dx*hw+dy*t/2, cy+dy*hw-dx*t/2),
                    (cx-dx*hw+dy*t/2, cy-dy*hw-dx*t/2)])
    return rect, on

def connectivity(layout):
    f = layout['facade']
    band = OUT.difference(OUT.buffer(-f, join_style=2))
    ws, zero = [], []
    for w in layout['walls']:
        p = wall_poly(w['path'], w['thickness'])
        if p is None:
            zero.append(LineString(w['path']))
        else:
            ws.append(p)
    rects = []
    bad = []
    for d in layout['doors']:
        r, on = door_rect(d, layout)
        if r is None:
            bad.append(('door not on wall', d))
        else:
            rects.append((r, d['kind']))
    res = {}
    for mode in ('room', 'all'):
        cut = unary_union([r for r, k in rects if mode == 'all' or k == 'room'])
        solid = unary_union([band] + ws)
        if mode == 'room':
            solid = unary_union([solid] + CORES)
        solid = solid.difference(cut)
        free = OUT.difference(solid)
        parts = list(free.geoms) if hasattr(free, 'geoms') else [free]
        out = []
        for p in parts:
            cur = [p]
            for ln in zero:
                nxt = []
                for q in cur:
                    if q.intersects(ln):
                        try:
                            nxt.extend(list(split(q, ln).geoms))
                        except Exception:
                            nxt.append(q)
                    else:
                        nxt.append(q)
                cur = nxt
            out.extend([q for q in cur if q.area > 1e-5])
        res[mode] = out
    # report: which labels share a component
    for mode in ('room', 'all'):
        groups = {}
        for lb in layout['labels']:
            pt = Point(lb['at'])
            hit = [i for i, r in enumerate(res[mode]) if r.contains(pt)]
            groups.setdefault(tuple(hit), []).append((lb.get('unit'), lb['type']))
        print(mode, 'components:', len(res[mode]))
        if mode == 'room':
            for k, v in groups.items():
                us = set(x[0] for x in v)
                if len(us) != 1 or None in us:
                    print('   MIXED', k, v)
            print('   unit groups:', sorted(len(v) for v in groups.values()))
        else:
            print('   group sizes:', sorted(len(v) for v in groups.values()))
    return bad, res

