import json, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(DATA['outline'])
cores = [Polygon(c['polygon']) for c in DATA['cores']]

def load(path):
    return json.load(open(path))

def spaces(L):
    facade = L['facade']
    inner = outline.buffer(-facade, join_style=2)
    wallpolys = []
    zerolines = []
    for w in L['walls']:
        ls = LineString(w['path'])
        t = w['thickness']
        if t > 0:
            wallpolys.append(ls.buffer(t/2, cap_style=2, join_style=2))
        else:
            zerolines.append(ls)
    solid = unary_union(wallpolys + cores)
    free = inner.difference(solid)
    # split by zero-thickness lines
    if zerolines:
        geoms = [free]
        for ls in zerolines:
            new = []
            for g in geoms:
                new.extend(split(g, ls).geoms)
            geoms = new
        free = unary_union(geoms)
    polys = [g for g in (free.geoms if hasattr(free, 'geoms') else [free]) if g.area > 1e-6]
    return polys, solid, inner

def report(path):
    L = load(path)
    polys, solid, inner = spaces(L)
    labels = L['labels']
    assigned = {}
    print(f"{len(polys)} spaces")
    unit_areas = {}
    unlabeled = []
    for i, p in enumerate(polys):
        lab = None
        for j, lb in enumerate(labels):
            if p.covers(Point(lb['at'])):
                lab = lb; break
        if lab is None:
            unlabeled.append((i, round(p.area,3), p.representative_point().coords[0]))
            continue
        assigned[i] = lab
        u = lab.get('unit')
        key = (u, lab['type'])
        unit_areas.setdefault(u, []).append((lab['type'], round(p.area,2)))
        print(f"space {i}: unit={u} type={lab['type']} area={p.area:.2f}")
    for u in sorted(unit_areas, key=lambda x: (x is None, x)):
        tot = sum(a for _, a in unit_areas[u])
        print(f"unit {u}: total {tot:.2f}  rooms: {unit_areas[u]}")
    if unlabeled:
        print("UNLABELED:", unlabeled)
    # label clear of walls?
    for lb in labels:
        pt = Point(lb['at'])
        if solid.covers(pt) or not inner.covers(pt):
            print("BAD LABEL POINT:", lb)
    # demising: unit space touching core directly
    for i, p in enumerate(polys):
        if i in assigned and assigned[i].get('unit') is not None:
            for c in cores:
                if p.distance(c) < 1e-6:
                    print("DEMISING FAIL: space", i, assigned[i], "touches core")
    # door connectivity graph
    n = len(polys)
    adj = {i: set() for i in range(n)}
    for d in L['doors']:
        pt = Point(d['at'])
        # find wall direction
        best = None
        for w in L['walls']:
            ls = LineString(w['path'])
            if ls.distance(pt) < w['thickness']/2 + 0.02:
                best = w; break
        if best is None:
            print("DOOR NOT ON WALL:", d); continue
        ls = LineString(best['path'])
        # local direction
        dist = ls.project(pt)
        p1 = ls.interpolate(max(0, dist-0.05)); p2 = ls.interpolate(min(ls.length, dist+0.05))
        dx, dy = p2.x-p1.x, p2.y-p1.y
        ln = (dx*dx+dy*dy)**0.5
        nx, ny = -dy/ln, dx/ln
        off = best['thickness']/2 + 0.06
        a = Point(d['at'][0]+nx*off, d['at'][1]+ny*off)
        b = Point(d['at'][0]-nx*off, d['at'][1]-ny*off)
        ia = next((i for i,p in enumerate(polys) if p.covers(a)), None)
        ib = next((i for i,p in enumerate(polys) if p.covers(b)), None)
        if ia is None or ib is None:
            # maybe door opens to core
            ca = any(c.covers(a) for c in cores); cb = any(c.covers(b) for c in cores)
            if ia is None and not ca: print("DOOR side a nowhere:", d)
            if ib is None and not cb: print("DOOR side b nowhere:", d)
            continue
        adj[ia].add(ib); adj[ib].add(ia)
    # reachability per unit from entrance
    for u in [0,1]:
        rooms = [i for i in assigned if assigned[i].get('unit')==u]
        ent = [i for i in rooms if any(d['kind']=='entrance' for d in L['doors'])]
        # find entrance spaces: space adjacent to public corridor or core via entrance door
        start = None
        for d in L['doors']:
            if d['kind']!='entrance': continue
            pt = Point(d['at'])
            for w in L['walls']:
                ls = LineString(w['path'])
                if ls.distance(pt) < w['thickness']/2+0.02:
                    dist = ls.project(pt)
                    p1 = ls.interpolate(max(0,dist-0.05)); p2 = ls.interpolate(min(ls.length,dist+0.05))
                    dx,dy = p2.x-p1.x,p2.y-p1.y; ln=(dx*dx+dy*dy)**0.5
                    nx,ny=-dy/ln,dx/ln; off=w['thickness']/2+0.06
                    for s in (1,-1):
                        q = Point(d['at'][0]+s*nx*off, d['at'][1]+s*ny*off)
                        for i in rooms:
                            if polys[i].covers(q): start=i
                    break
        if start is None:
            print(f"unit {u}: NO ENTRANCE FOUND"); continue
        seen={start}; stack=[start]
        while stack:
            x=stack.pop()
            for y in adj[x]:
                if y not in seen and y in rooms:
                    seen.add(y); stack.append(y)
        missing=[assigned[i] for i in rooms if i not in seen]
        if missing: print(f"unit {u}: UNREACHABLE {missing}")
        else: print(f"unit {u}: all rooms reachable")
    # room count check
    for u,prog in [(0,3.5),(1,4.5)]:
        types=[t for t,_ in unit_areas.get(u,[])]
        count = types.count('living')+types.count('bedroom')+0.5*types.count('kitchen')
        print(f"unit {u}: room convention {count} (target {prog})")

if __name__=='__main__':
    report(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json')
