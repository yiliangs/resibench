import json, sys
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
import geom
from rot import ROUT, RCORES, to_xy

def check(layout, outline, cores, tag):
    geom.OUTLINE = outline
    geom.CORES = cores
    comps, solid = geom.compute(layout)
    labs = layout['labels']
    hit = {}
    for li, l in enumerate(labs):
        hs = [i for i, c in enumerate(comps) if c.contains(Point(l['at']))]
        if len(hs) != 1:
            print(tag, 'LABEL BAD', li, l['type'], l.get('unit'), hs)
        else:
            hit[hs[0]] = li
    unlab = [(i, round(c.area, 2)) for i, c in enumerate(comps) if i not in hit]
    if unlab:
        print(tag, 'UNLABELLED', unlab)
    # open-plan merged comps
    bands = [geom.wall_band(w) for w in layout['walls'] if w['thickness'] > 0]
    solid2 = unary_union(bands + cores + [geom.facade_band(layout['facade'])])
    free2 = outline.difference(solid2)
    mcomps = [free2] if free2.geom_type == 'Polygon' else [g for g in free2.geoms if g.area > 0.01]
    mmap = {}
    for i, c in enumerate(comps):
        rp = c.representative_point()
        for j, m in enumerate(mcomps):
            if m.contains(rp):
                mmap[i] = j
                break
    # doors
    walls = layout['walls']
    edges = {}
    for di, d in enumerate(layout['doors']):
        p = Point(d['at'])
        on = []
        for wi, w in enumerate(walls):
            ls = LineString(w['path'])
            if ls.distance(p) < 0.02:
                # within segment span
                pr = ls.interpolate(ls.project(p))
                if pr.distance(p) < 0.02:
                    on.append(wi)
        if not on:
            print(tag, 'DOOR NOT ON WALL', di, d)
            continue
        # sides
        w = walls[on[0]]
        ls = LineString(w['path'])
        t = ls.project(p)
        pa = ls.interpolate(max(0, t - 0.01))
        pb = ls.interpolate(min(ls.length, t + 0.01))
        dx, dy = pb.x - pa.x, pb.y - pa.y
        n = (-dy, dx)
        nl = (n[0] ** 2 + n[1] ** 2) ** 0.5 or 1
        n = (n[0] / nl, n[1] / nl)
        off = max(w['thickness'], 0.02) / 2 + 0.06
        sa = Point(p.x + n[0] * off, p.y + n[1] * off)
        sb = Point(p.x - n[0] * off, p.y - n[1] * off)
        ca = [j for j, m in enumerate(mcomps) if m.contains(sa)]
        cb = [j for j, m in enumerate(mcomps) if m.contains(sb)]
        if not ca or not cb or ca[0] == cb[0]:
            print(tag, 'DOOR SIDES BAD', di, d, ca, cb)
            continue
        a, b = ca[0], cb[0]
        la = [labs[hit[i]] for i in comps_idx(comps, mcomps, a) if i in hit]
        lb = [labs[hit[i]] for i in comps_idx(comps, mcomps, b) if i in hit]
        ua = set(l.get('unit') for l in la)
        ub = set(l.get('unit') for l in lb)
        if d['kind'] == 'entrance':
            if not ((ua == {None} and ub != {None}) or (ub == {None} and ua != {None})):
                print(tag, 'ENTRANCE KIND BAD', di, d, ua, ub)
        else:
            if ua != ub or None in ua:
                print(tag, 'ROOM DOOR BAD', di, d, ua, ub)
        edges.setdefault(a, set()).add(b)
        edges.setdefault(b, set()).add(a)
    # connectivity per unit
    pub = [j for j, m in enumerate(mcomps) if any(labs[hit[i]].get('unit') is None for i in comps_idx(comps, mcomps, j) if i in hit)]
    for u in range(4):
        nodes = [j for j, m in enumerate(mcomps) if any(labs[hit[i]].get('unit') == u for i in comps_idx(comps, mcomps, j) if i in hit)]
        seen = set(pub)
        stack = list(pub)
        while stack:
            x = stack.pop()
            for y in edges.get(x, ()):
                if y not in seen:
                    seen.add(y); stack.append(y)
        bad = [j for j in nodes if j not in seen]
        if bad:
            print(tag, 'UNIT UNREACHABLE', u, [(round(mcomps[j].area, 1), [labs[hit[i]]['type'] for i in comps_idx(comps, mcomps, j) if i in hit]) for j in bad])
    # areas
    tot = {}
    for i, li in hit.items():
        u = labs[li].get('unit')
        if labs[li]['type'] == 'balcony':
            continue
        tot[u] = tot.get(u, 0) + comps[i].area
    print(tag, 'net', {k: round(v, 1) for k, v in sorted(tot.items(), key=lambda x: (x[0] is None, x[0]))})
    cov = (sum(c.area for c in comps) + solid.intersection(outline).area) / outline.area
    print(tag, 'coverage', round(cov, 4))
    # room counts
    for u in range(4):
        ts = [labs[li]['type'] for i, li in hit.items() if labs[li].get('unit') == u]
        print(tag, 'unit', u, 'rooms', ts.count('living') + ts.count('bedroom') + 0.5 * ts.count('kitchen'), sorted(ts))
    return comps, hit

def comps_idx(comps, mcomps, j):
    return [i for i, c in enumerate(comps) if mcomps[j].contains(c.representative_point())]

if __name__ == '__main__':
    L = json.load(open('/home/agent/work/layout_uv.json'))
    check(L, ROUT, RCORES, 'UV')
