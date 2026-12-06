import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import get_parts
from frame import to_world, to_local, R, Rinv

data = json.load(open('/home/agent/work/dev/input.json'))
OUTLINE = Polygon([to_local(p) for p in data['outline']])
CORE = Polygon([to_local(p) for p in data['cores'][0]['polygon']])

def wall_band_local(path, t):
    ls = LineString(path)
    if t <= 0:
        return None
    return ls.buffer(t/2.0, cap_style=3, join_style=2)  # flat cap, mitre join

def build(design, verbose=True):
    f = design['facade']
    usable = OUTLINE.buffer(-f, join_style=2)
    # walls in world coords (as the converter sees them, rounded)
    bands = []
    zero_lines = []
    for w in design['walls']:
        lp = [to_local(p) for p in w['path']]
        if w['thickness'] > 0:
            b = wall_band_local(lp, w['thickness'])
            bands.append(b)
        else:
            zero_lines.append(LineString(lp))
    wallunion = unary_union(bands) if bands else Polygon()
    free = usable.difference(wallunion).difference(CORE)
    parts = [g for g in get_parts(free) if g.geom_type == 'Polygon']
    # split by zero-thickness lines
    final = []
    for p in parts:
        pieces = [p]
        for zl in zero_lines:
            nxt = []
            for pc in pieces:
                if pc.intersects(zl):
                    try:
                        r = split(pc, zl)
                        nxt.extend([g for g in get_parts(r) if g.geom_type=='Polygon'])
                    except Exception:
                        nxt.append(pc)
                else:
                    nxt.append(pc)
            pieces = nxt
        final.extend(pieces)
    # label assignment
    labels = []
    for lb in design['labels']:
        ll = to_local(lb['at'])
        labels.append((ll, lb))
    rooms = []
    unlabeled = []
    for p in final:
        if p.area < 0.02:
            continue
        hit = None
        for ll, lb in labels:
            if p.contains(Point(ll)):
                hit = lb; break
        if hit is None:
            unlabeled.append(p)
        else:
            rooms.append((p, hit))
    # check label clear of walls
    problems = []
    for ll, lb in labels:
        pt = Point(ll)
        if not usable.contains(pt):
            problems.append(f"label {lb} outside usable")
        if wallunion.contains(pt):
            problems.append(f"label {lb} inside wall band")
        if CORE.contains(pt):
            problems.append(f"label {lb} inside core")
    # door connectivity graph
    def room_at(pt):
        for i,(p,hit) in enumerate(rooms):
            if p.contains(Point(pt)) or p.distance(Point(pt)) < 1e-6:
                return i
        return None
    n = len(rooms)
    adj = {i:set() for i in range(n)}
    door_info = []
    for d in design['doors']:
        dl = to_local(d['at'])
        # find wall direction: nearest wall segment
        best = None; bestd = 1e9
        for w in design['walls']:
            lp = [to_local(p) for p in w['path']]
            ls = LineString(lp)
            dd = ls.distance(Point(dl))
            if dd < bestd:
                bestd = dd; best = (w, lp)
        if best is None or bestd > 0.15:
            problems.append(f"door {d} not on a wall (dist {bestd:.3f})")
            continue
        w, lp = best
        ls = LineString(lp)
        # tangent at projection
        s = ls.project(Point(dl))
        eps = 0.01
        p1 = ls.interpolate(max(0, s-eps)); p2 = ls.interpolate(min(ls.length, s+eps))
        tang = np.array([p2.x-p1.x, p2.y-p1.y]); tang /= np.linalg.norm(tang)
        nor = np.array([-tang[1], tang[0]])
        t = max(w['thickness'], 0.0)
        off = t/2 + 0.06
        a = room_at(np.array(dl)+nor*off)
        b = room_at(np.array(dl)-nor*off)
        door_info.append((d, a, b))
        if a is None or b is None:
            problems.append(f"door {d} sides unresolved {a},{b}")
        else:
            adj[a].add(b); adj[b].add(a)
    # open-plan adjacency: rooms touching along a zero-thickness line (no wall)
    for zl in zero_lines:
        c = np.array(zl.coords); d = c[-1]-c[0]; d = d/np.linalg.norm(d)
        nrm = np.array([-d[1], d[0]])
        strip = zl.buffer(0.04, cap_style=2)
        touching = []
        for i,(p,h) in enumerate(rooms):
            if p.intersection(strip).area > 0.1:
                rp = np.array(p.representative_point().coords)[0]
                side = np.sign(np.dot(rp - c[0], nrm))
                touching.append((i, side))
        for i,si in touching:
            for j,sj in touching:
                if i != j and si != sj:
                    adj[i].add(j); adj[j].add(i)
    # areas
    unit_areas = {}
    room_report = []
    for p, hit in rooms:
        u = hit.get('unit', None)
        key = (u, hit['type'])
        room_report.append((u, hit['type'], round(p.area,2), [round(c,2) for c in to_world(list(p.representative_point().coords)[0])]))
        if u is not None and hit['type'] != 'balcony':
            unit_areas[u] = unit_areas.get(u, 0) + p.area
    if verbose:
        print('--- rooms ---')
        for r in sorted(room_report, key=lambda r:(str(r[0]), r[1])):
            print(r)
        print('--- unit net areas ---')
        for u,a in sorted(unit_areas.items(), key=lambda kv: str(kv[0])):
            tgt = data['programme'][u]['net_area']
            print(f"unit {u}: {a:.2f}  target {tgt}  diff {a-tgt:+.2f} ({100*(a-tgt)/tgt:+.1f}%)")
        print('--- unlabeled (unused) ---')
        tot = 0
        for p in unlabeled:
            tot += p.area
            if p.area > 0.3:
                print(round(p.area,2), [round(c,2) for c in to_world(list(p.representative_point().coords)[0])], 'bounds_local', [round(v,2) for v in p.bounds])
        print('unused total', round(tot,2))
        print('--- problems ---')
        for pr in problems: print(pr)
        # connectivity: public corridor roots
        roots = [i for i,(p,h) in enumerate(rooms) if h['type']=='corridor' and h.get('unit') is None]
        seen = set(roots); stack=list(roots)
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y not in seen:
                    seen.add(y); stack.append(y)
        unreach = [(rooms[i][1], round(rooms[i][0].area,2)) for i in range(n) if i not in seen]
        print('unreachable from public corridor:', unreach)
        # entrance doors check
        for d,a,b in door_info:
            if d['kind']=='entrance':
                ta = rooms[a][1] if a is not None else None
                tb = rooms[b][1] if b is not None else None
                ok = (ta and tb) and ((ta['type']=='corridor' and ta.get('unit') is None) != (tb['type']=='corridor' and tb.get('unit') is None))
                if not ok: print('BAD entrance door', d, ta, tb)
    return rooms, unit_areas, problems

if __name__ == '__main__':
    design = json.load(open(sys.argv[1]))
    build(design)
