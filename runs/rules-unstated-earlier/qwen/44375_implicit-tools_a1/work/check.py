import json, sys
from shapely.geometry import LineString, Point, Polygon, MultiPolygon
from shapely.ops import unary_union, split
from geom import OUTLINE, CORES, CORE_UNION, DATA

def build_obstacles(layout):
    fac = layout['facade']
    band = OUTLINE.difference(OUTLINE.buffer(-fac, join_style=2))
    obs = [band, CORE_UNION]
    for w in layout['walls']:
        if w['thickness'] > 0:
            obs.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
    return unary_union(obs)

def components(layout):
    from shapely.ops import split
    from shapely.geometry import MultiLineString
    obs = build_obstacles(layout)
    free = OUTLINE.difference(obs)
    zero = [LineString(w['path']).buffer(0.004, cap_style=2, join_style=2)
            for w in layout['walls'] if w['thickness'] == 0]
    if zero:
        free = free.difference(unary_union(zero))
    parts = list(free.geoms) if hasattr(free, 'geoms') else [free]
    return [p for p in parts if p.area > 0.05]

def door_openings(layout):
    # a door removes a segment of wall: model as thin rectangle across the wall
    rects = []
    for d in layout['doors']:
        x, y = d['at']; w = d['width']
        # find wall containing point
        best = None
        for wl in layout['walls']:
            ls = LineString(wl['path'])
            if ls.distance(Point(x, y)) < wl['thickness']/2 + 0.02:
                best = wl; break
        if best is None:
            rects.append(('facade', Point(x,y).buffer(w/2)))
            continue
        ls = LineString(best['path'])
        # project to get direction
        t = ls.project(Point(x, y))
        eps = 0.05
        p1 = ls.interpolate(max(0, t-eps)); p2 = ls.interpolate(min(ls.length, t+eps))
        dx, dy = p2.x-p1.x, p2.y-p1.y
        L = (dx*dx+dy*dy)**0.5 or 1
        dx, dy = dx/L, dy/L
        # opening rectangle along wall direction, width w, across thickness+margin
        th = best['thickness'] + 0.3
        nx, ny = -dy, dx
        cx, cy = x, y
        corners = [(cx+dx*w/2+nx*th/2, cy+dy*w/2+ny*th/2),
                   (cx+dx*w/2-nx*th/2, cy+dy*w/2-ny*th/2),
                   (cx-dx*w/2-nx*th/2, cy-dy*w/2-ny*th/2),
                   (cx-dx*w/2+nx*th/2, cy-dy*w/2+ny*th/2)]
        rects.append((best, Polygon(corners)))
    return rects

def analyse(layout, verbose=True):
    comps = components(layout)
    openings = door_openings(layout)
    # free space with doors open
    obs = build_obstacles(layout)
    door_union = unary_union([r for _, r in openings])
    free_open = OUTLINE.difference(obs.difference(door_union))
    oparts = list(free_open.geoms) if isinstance(free_open, MultiPolygon) else [free_open]
    oparts = [p for p in oparts if p.area > 0.05]
    # map each closed component to open component
    def open_id(pt):
        for i, p in enumerate(oparts):
            if p.covers(pt): return i
        return None
    comp_open = [open_id(c.representative_point()) for c in comps]
    # labels
    labels = layout['labels']
    lab_comp = []
    for lb in labels:
        pt = Point(lb['at'])
        ci = None
        for i, c in enumerate(comps):
            if c.covers(pt): ci = i; break
        lab_comp.append(ci)
    # adjacency via doors: which closed comps each door connects
    door_links = []
    core_touch = []
    for (wl, rect), d in zip(openings, layout['doors']):
        touched = [i for i, c in enumerate(comps) if c.intersection(rect).area > 0.02]
        door_links.append((d, touched))
        core_touch.append(rect.intersection(CORE_UNION).area > 0.02)
    # unit areas
    units = {}
    seen = set()
    for lb, ci in zip(labels, lab_comp):
        if ci is None: continue
        u = lb.get('unit')
        if u is None: continue
        if lb['type'] == 'balcony': continue
        if (u, ci) in seen: continue
        seen.add((u, ci))
        units.setdefault(u, 0.0)
        units[u] += comps[ci].area
    report = {'components': len(comps), 'labels': len(labels)}
    if verbose:
        print('== closed components (area, label) ==')
        for i, c in enumerate(comps):
            ls = [lb for lb, ci in zip(labels, lab_comp) if ci == i]
            tag = ','.join(f"{l['type']}{l.get('unit','')}" for l in ls) or 'UNLABELED'
            print(f'  [{i}] {c.area:7.2f}  {tag}  bounds={[round(v,1) for v in c.bounds]}')
        print('== unit net areas ==')
        for p in DATA['programme']:
            u = p['unit_index']; got = units.get(u, 0)
            print(f"  unit{u} target {p['net_area']:6.1f} got {got:7.2f} diff {got-p['net_area']:+6.2f}")
        print('== doors ==')
        for d, touched in door_links:
            tags = []
            for i in touched:
                ls = [lb for lb, ci in zip(labels, lab_comp) if ci == i]
                tags.append(','.join(f"{l['type']}{l.get('unit','')}" for l in ls) or f'comp{i}')
            print(f"  {d['kind']:8s} at {d['at']} w{d['width']} -> {tags}")
        # room counts
        print('== room counts ==')
        for p in DATA['programme']:
            u = p['unit_index']
            ls = [lb for lb in labels if lb.get('unit') == u]
            liv = sum(1 for l in ls if l['type'] == 'living')
            bed = sum(1 for l in ls if l['type'] == 'bedroom')
            kit = sum(1 for l in ls if l['type'] == 'kitchen')
            need = p['rooms'] - 0.5
            ok = (liv + bed == need) and kit >= 1
            print(f"  unit{u} rooms {p['rooms']} living {liv} bed {bed} kitchen {kit} -> {'OK' if ok else 'BAD'}")
        # unlabeled
        unl = [i for i, c in enumerate(comps) if not any(ci == i for ci in lab_comp)]
        print('unlabeled comps:', [(i, round(comps[i].area,2)) for i in unl])
        # labels not placed
        bad = [lb for lb, ci in zip(labels, lab_comp) if ci is None]
        print('labels in wall/none:', bad)
        # duplicate labels same comp
        from collections import Counter
        cnt = Counter(ci for ci in lab_comp if ci is not None)
        print('comps with >1 label:', [i for i, n in cnt.items() if n > 1])
    # ---- connectivity / egress ----
    import collections
    n = len(comps)
    CORE = n
    adj = collections.defaultdict(set)
    for i in range(n):
        if comp_open[i] is not None:
            for j in range(n):
                if j != i and comp_open[j] == comp_open[i]:
                    adj[i].add(j); adj[j].add(i)
    for k, (d, touched) in enumerate(door_links):
        tt = list(touched) + ([CORE] if core_touch[k] else [])
        for a in tt:
            for b in tt:
                if a != b: adj[a].add(b); adj[b].add(a)
    def reach(src, allowed):
        seen = {src}; stack = [src]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y in allowed and y not in seen:
                    seen.add(y); stack.append(y)
        return seen
    unit_of = {}
    for lb, ci in zip(labels, lab_comp):
        if ci is not None and lb.get('unit') is not None:
            unit_of[ci] = lb['unit']
    pub = {ci for ci in range(n) if any(lb.get('unit') is None and lb['type'] == 'corridor' and ci2 == ci for lb, ci2 in zip(labels, lab_comp))}
    problems = []
    for p in DATA['programme']:
        u = p['unit_index']
        uc = {ci for ci, uu in unit_of.items() if uu == u}
        allowed = uc | {CORE} | pub
        ent = [ (d,t) for k,(d,t) in enumerate(door_links) if d['kind']=='entrance' and any(ci in uc for ci in t) and (any(ci in pub for ci in t) or core_touch[k]) ]
        if not ent: problems.append(f'unit{u}: no entrance to public corridor/stair')
        start = next(iter(uc))
        r = reach(start, uc | pub | {CORE})
        missing = uc - r
        if missing: problems.append(f'unit{u}: rooms not reachable {[round(comps[m].area,1) for m in missing]}')
    # public corridor reaches core
    for c in pub:
        if CORE not in reach(c, pub | {CORE}):
            problems.append(f'public corridor comp{c} does not reach staircase')
    # doors between different units
    for d, t in door_links:
        us = {unit_of[ci] for ci in t if ci in unit_of}
        if len(us) > 1: problems.append(f'door at {d["at"]} joins different units {us}')
    if verbose:
        print('== connectivity ==')
        print('  problems:', problems if problems else 'NONE')
    return comps, lab_comp, door_links, units

if __name__ == '__main__':
    layout = json.load(open(sys.argv[1] if len(sys.argv) > 1 else '/home/agent/work/layout.json'))
    analyse(layout)
