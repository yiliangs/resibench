import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import geom
from model import Layout, band

OUT = geom.outline
FAC = 0.3

def validate(L, verbose=True):
    comps, wb, fb, cb = L.build()
    issues = []
    # map label -> component
    lab_comp = {}
    comp_rooms = []
    for c in comps:
        hits = [(t, s, typ, u) for (t, s, typ, u) in L.labels if c.contains(Point(t, s))]
        if not hits:
            if c.area > 0.02:
                issues.append('unlabeled space %.2f at %s' % (c.area, c.centroid.coords[0]))
            comp_rooms.append(None)
            continue
        if len(hits) > 1:
            issues.append('multiple labels in one space: %s' % [(h[2], h[3]) for h in hits])
        comp_rooms.append(hits[0])
        lab_comp[hits[0]] = c
    # door graph
    graph = {}
    for (t, s, w, kind) in L.doors:
        p = Point(t, s)
        best = None
        for (path, th) in L.walls:
            if th <= 0:
                continue
            ls = LineString(path)
            d = ls.distance(p)
            if d < 0.02 and (best is None or d < best[0]):
                best = (d, path, th, ls)
        if best is None:
            issues.append('door (%.2f,%.2f) not on any wall' % (t, s))
            continue
        d, path, th, ls = best
        # local direction
        pr = ls.project(p)
        a = ls.interpolate(max(0, pr-0.05)); b = ls.interpolate(min(ls.length, pr+0.05))
        dx, dy = b.x-a.x, b.y-a.y
        n = math.hypot(dx, dy)
        if n == 0:
            issues.append('door degenerate'); continue
        nx, ny = -dy/n, dx/n
        off = th/2+0.06
        sides = []
        for sgn in (1, -1):
            q = Point(t+nx*off*sgn, s+ny*off*sgn)
            hit = None
            for i, c in enumerate(comps):
                if c.contains(q):
                    hit = comp_rooms[i]
                    break
            sides.append(hit)
        if sides[0] is None or sides[1] is None:
            issues.append('door (%.2f,%.2f) side missing: %s' % (t, s, sides))
        graph.setdefault(sides[0], set()).add(sides[1])
        graph.setdefault(sides[1], set()).add(sides[0])
        # door fits wall segment? check opening endpoints inside wall band
        for sgn in (1, -1):
            e = Point(t+dx/n*w/2*sgn, s+dy/n*w/2*sgn)
            if ls.distance(e) > 0.02:
                issues.append('door (%.2f,%.2f) opening runs off wall' % (t, s))
    # open-plan (zero thickness) connections
    def side_hit(q):
        for i, c in enumerate(comps):
            if c.contains(q):
                return comp_rooms[i]
        return None
    for (path, th) in L.walls:
        if th > 0:
            continue
        ls = LineString(path)
        for frac in (0.25, 0.5, 0.75):
            p = ls.interpolate(frac, normalized=True)
            a = ls.interpolate(max(0, frac-0.02), normalized=True)
            b = ls.interpolate(min(1, frac+0.02), normalized=True)
            dx, dy = b.x-a.x, b.y-a.y
            n = math.hypot(dx, dy)
            if n == 0: continue
            nx, ny = -dy/n, dx/n
            h1 = side_hit(Point(p.x+nx*0.02, p.y+ny*0.02))
            h2 = side_hit(Point(p.x-nx*0.02, p.y-ny*0.02))
            if h1 and h2:
                graph.setdefault(h1, set()).add(h2)
                graph.setdefault(h2, set()).add(h1)
    # connectivity per unit
    pub = [r for r in comp_rooms if r and r[3] is None]
    for u in range(4):
        rooms = [r for r in comp_rooms if r and r[3] == u]
        ent = [r for r in rooms if any(kind == 'entrance' for (t, s, w, kind) in L.doors
                                     if r in graph and False)]
        # entrance doors: find doors of kind entrance adjacent to a room of unit u
        ent_rooms = set()
        for (t, s, w, kind) in L.doors:
            if kind != 'entrance':
                continue
            p = Point(t, s)
            for (path, th) in L.walls:
                if th <= 0: continue
                ls = LineString(path)
                if ls.distance(p) < 0.02:
                    pr = ls.project(p)
                    a = ls.interpolate(max(0, pr-0.05)); b = ls.interpolate(min(ls.length, pr+0.05))
                    dx, dy = b.x-a.x, b.y-a.y; n = math.hypot(dx, dy)
                    if n == 0: continue
                    nx, ny = -dy/n, dx/n
                    for sgn in (1, -1):
                        q = Point(t+nx*(th/2+0.06)*sgn, s+ny*(th/2+0.06)*sgn)
                        for i, c in enumerate(comps):
                            if c.contains(q) and comp_rooms[i] and comp_rooms[i][3] == u:
                                ent_rooms.add(comp_rooms[i])
                    break
        if not ent_rooms:
            issues.append('unit %d has no entrance door' % u)
        # BFS from entrance rooms
        seen = set(ent_rooms)
        stack = list(ent_rooms)
        while stack:
            r = stack.pop()
            for nb in graph.get(r, ()):
                if nb is not None and nb not in seen and nb[3] == u:
                    seen.add(nb); stack.append(nb)
        for r in rooms:
            if r not in seen:
                issues.append('unit %d room %s not reachable from entrance' % (u, r[2]))
            if r[2] == 'bedroom':
                nbs = [x for x in graph.get(r, ()) if x is not None and x[3] == u]
                if nbs and all(x[2] == 'bedroom' for x in nbs):
                    issues.append('unit %d bedroom only reached through another bedroom' % u)
        # entrance must touch public corridor
        ok = False
        for r in ent_rooms:
            for nb in graph.get(r, ()):
                if nb is not None and nb[3] is None:
                    ok = True
        if not ok:
            issues.append('unit %d entrance not connected to public corridor' % u)
    # window frontage
    open_kitchens = set()
    for h1, nbs in graph.items():
        if h1 and h1[2] == 'kitchen':
            for h2 in nbs:
                if h2 and h2[2] == 'living' and h2[3] == h1[3]:
                    open_kitchens.add(h1)
    for r, c in lab_comp.items():
        typ, u = r[2], r[3]
        if u is None: continue
        fr = c.buffer(0.05).intersection(fb).area/0.05
        if typ in ('living', 'bedroom') and fr < 1.0:
            issues.append('unit %d %s has no facade frontage (%.2f)' % (u, typ, fr))
        if typ == 'kitchen' and fr < 0.8 and r not in open_kitchens:
            issues.append('unit %d kitchen has no window (%.2f)' % (u, fr))
    # areas
    nets = {}
    for r, c in lab_comp.items():
        if r[3] is not None:
            nets[r[3]] = nets.get(r[3], 0)+c.area
    targets = {0: 90, 1: 89, 2: 74, 3: 75}
    for u, a in sorted(nets.items()):
        dev = (a-targets[u])/targets[u]*100
        if abs(dev) > 3:
            issues.append('unit %d net %.2f deviates %.2f%%' % (u, a, dev))
    tot = sum(nets.values())
    if abs(tot-328)/328*100 > 1:
        issues.append('total net %.2f deviates %.2f%%' % (tot, (tot-328)/328*100))
    # room count
    for u in range(4):
        rooms = [r for r in comp_rooms if r and r[3] == u]
        nb = sum(1 for r in rooms if r[2] == 'bedroom')
        nl = sum(1 for r in rooms if r[2] == 'living')
        nk = sum(1 for r in rooms if r[2] == 'kitchen')
        want = {0: 3, 1: 3, 2: 2, 3: 2}[u]
        if nb != want or nl != 1 or nk != 1:
            issues.append('unit %d room mix wrong: %d bed %d living %d kitchen' % (u, nb, nl, nk))
    # small rooms
    for r, c in lab_comp.items():
        if r[3] is None: continue
        mn = {'bedroom': 9.0, 'living': 18.0, 'kitchen': 5.0, 'bathroom': 2.5}.get(r[2])
        if mn and c.area < mn:
            issues.append('unit %d %s too small %.2f' % (r[3], r[2], c.area))
    if verbose:
        print('nets', {u: round(a, 2) for u, a in sorted(nets.items())}, 'total %.2f' % tot)
        print('ISSUES (%d):' % len(issues))
        for i in issues:
            print('  -', i)
    return issues, nets, lab_comp

if __name__ == '__main__':
    import layout
    kw = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    PP = dict(layout.P); PP.update(kw)
    L = layout.build(PP)
    L.report()
    validate(L)
