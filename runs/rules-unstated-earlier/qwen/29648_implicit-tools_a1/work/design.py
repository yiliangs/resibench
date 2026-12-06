import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
from shapely import get_parts

OUTLINE = [[3.98,4.9],[3.97,4.92],[2.88,7.83],[2.45,8.96],[1.22,12.26],[1.07,12.2],[0.83,12.85],[0.16,14.64],[0.12,14.63],[0.0,14.95],[1.33,15.45],[1.32,15.48],[5.92,17.21],[5.92,17.22],[7.35,17.75],[8.16,18.05],[11.68,19.37],[11.68,19.38],[12.06,19.52],[14.46,13.13],[14.47,13.13],[14.65,13.2],[14.75,12.95],[14.59,12.88],[14.85,12.17],[15.33,10.91],[15.49,10.97],[15.57,10.74],[15.58,10.72],[15.5,10.69],[15.39,10.65],[17.57,4.86],[17.57,4.85],[17.72,4.47],[7.0,0.45],[5.81,0.0],[5.71,0.26],[5.57,0.21],[3.83,4.84]]
CORES = [
 ("shaft", [[9.28,9.38],[9.56,8.64],[9.35,8.56],[9.07,9.3]]),
 ("staircase", [[13.87,10.32],[13.89,10.26],[11.28,9.29],[10.92,10.27],[10.91,10.27],[10.91,10.28],[10.9,10.31],[10.89,10.31],[10.9,10.28],[10.4,10.09],[9.97,11.25],[13.09,12.43],[13.88,10.33]]),
]
O = (5.81, 0.0)
U = (0.936, 0.352)
V = (-0.352, 0.936)

def to_ab(p):
    dx, dy = p[0]-O[0], p[1]-O[1]
    return (dx*U[0]+dy*U[1], dx*V[0]+dy*V[1])
def to_xy(p):
    return (O[0]+p[0]*U[0]+p[1]*V[0], O[1]+p[0]*U[1]+p[1]*V[1])

outline_ab = Polygon([to_ab(p) for p in OUTLINE])
cores_ab = [(t, Polygon([to_ab(p) for p in poly])) for t, poly in CORES]
FACADE = 0.3
interior = outline_ab.buffer(-FACADE, join_style=2)
facade_band = outline_ab.difference(interior)

WALLS = [
    ([(4.0,4.81),(12.6,4.81)], 0.2),
    ([(4.0,4.81),(4.0,9.1)], 0.2),
    ([(0.1,9.1),(8.6,9.1)], 0.2),
    ([(8.6,9.07),(8.6,12.4)], 0.2),
    ([(8.39,9.07),(11.19,9.07)], 0.15),
    ([(11.19,9.07),(12.8,9.07)], 0.2),
    # unit 0
    ([(3.8,9.1),(3.8,12.4)], 0.1),
    ([(0.1,12.4),(5.6,12.4)], 0.1),
    ([(6.7,9.1),(6.7,11.4)], 0.1),
    ([(3.8,11.4),(6.7,11.4)], 0.1),
    ([(5.6,12.4),(5.6,13.4)], 0.1),
    ([(5.6,13.4),(5.6,15.9)], 0.0),
    ([(5.6,13.4),(8.6,13.4)], 0.1),
    ([(5.6,12.4),(7.6,12.4)], 0.1),
    ([(7.6,12.4),(7.6,13.4)], 0.1),
    ([(8.6,12.4),(8.6,15.9)], 0.1),
    ([(8.6,12.4),(12.6,12.4)], 0.1),
    # unit 1
    ([(0.1,3.2),(4.0,3.2)], 0.1),
    ([(2.5,3.2),(2.5,6.1)], 0.1),
    ([(0.1,4.3),(2.5,4.3)], 0.1),
    ([(0.1,6.1),(4.0,6.1)], 0.1),
    ([(4.0,0.1),(4.0,3.2)], 0.1),
    ([(4.0,3.2),(4.0,4.81)], 0.0),
    ([(7.8,0.1),(7.8,4.81)], 0.0),
    ([(4.0,2.6),(7.8,2.6)], 0.0),
]

LABELS = [
    ((7.7,10.4), "corridor", 0),
    ((5.2,10.2), "bathroom", 0),
    ((1.9,10.8), "bedroom", 0),
    ((2.5,14.0), "living", 0),
    ((7.0,14.6), "kitchen", 0),
    ((10.5,14.0), "bedroom", 0),
    ((10.5,10.8), "bedroom", 0),
    ((6.5,12.9), "storeroom", 0),
    ((8.0,5.9), "corridor", None),
    ((3.2,4.7), "corridor", 1),
    ((1.3,3.75), "storeroom", 1),
    ((1.3,5.2), "bathroom", 1),
    ((2.0,7.7), "bedroom", 1),
    ((2.0,1.7), "bedroom", 1),
    ((5.9,1.4), "kitchen", 1),
    ((5.9,3.8), "dining", 1),
    ((10.1,2.6), "living", 1),
]

DOORS = [
    ((7.3,9.1), 0.95, "entrance"),
    ((5.5,4.81), 1.0, "entrance"),
    ((3.8,11.9), 0.85, "room"),
    ((4.6,12.4), 0.85, "room"),
    ((6.7,10.3), 0.8, "room"),
    ((8.6,11.0), 0.85, "room"),
    ((8.6,12.9), 0.85, "room"),
    ((6.2,12.4), 0.7, "room"),
    ((3.2,3.2), 0.85, "room"),
    ((2.5,3.75), 0.7, "room"),
    ((2.5,5.2), 0.8, "room"),
    ((3.2,6.1), 0.85, "room"),
]

def build():
    polys = []
    lines = []
    for p,t in WALLS:
        ls = LineString(p)
        if t == 0: lines.append(ls)
        else: polys.append(ls.buffer(t/2, cap_style=2, join_style=2))
    solids = unary_union(polys + [c for _,c in cores_ab])
    rem = interior.difference(solids)
    pieces = [g for g in get_parts(rem) if isinstance(g, Polygon)]
    from shapely.ops import polygonize
    out = []
    for pc in pieces:
        lns = [ln for ln in lines if ln.intersects(pc)]
        if not lns:
            out.append(pc); continue
        rings = unary_union([pc.boundary] + lns)
        for f in polygonize(rings):
            if pc.covers(f.representative_point()):
                out.append(f)
    return [p for p in out if p.area > 0.05]

def find_space(spaces, pt):
    p = Point(pt)
    for s in spaces:
        if s.covers(p): return s
    return None

def main():
    spaces = build()
    print("interior area", round(interior.area,2), "n spaces", len(spaces))
    labelled = []
    for s in spaces:
        lab = None
        for at, typ, unit in LABELS:
            if s.covers(Point(at)):
                lab = (typ, unit); break
        if lab is None:
            print("UNLABELLED space area", round(s.area,3), "at", [round(v,2) for v in s.representative_point().coords[0]])
        else:
            labelled.append((s, lab))
    tot = {}
    for s,(typ,unit) in sorted(labelled, key=lambda x:(str(x[1][1]),x[1][0])):
        print(f"{typ:10s} unit={unit} area={s.area:6.2f}")
        if unit is not None: tot[unit] = tot.get(unit,0)+s.area
    print("NET TOTALS:", {k: round(v,2) for k,v in tot.items()})
    seen = {}
    for at,typ,unit in LABELS:
        s = find_space(spaces, at)
        if s is None: print("LABEL IN WALL/OUTSIDE:", at, typ)
        else:
            if id(s) in seen: print("DUPLICATE LABEL SPACE:", typ, seen[id(s)])
            seen[id(s)] = typ
    def name(s):
        if s is None: return "???"
        for s2,(typ,unit) in labelled:
            if s2 is s: return f"{typ}{unit if unit is not None else ''}"
        return "unlabelled"
    for at,w,kind in DOORS:
        p = Point(at); best=None
        for path,t in WALLS:
            ls = LineString(path)
            if ls.distance(p) <= max(t/2,0.001)+0.02: best=(path,t,ls); break
        if best is None: print("DOOR NOT ON WALL:", at); continue
        path,t,ls = best
        pr = ls.project(p); eps=0.05
        p1 = ls.interpolate(max(pr-eps,0)); p2 = ls.interpolate(min(pr+eps,ls.length))
        dx,dy = p2.x-p1.x, p2.y-p1.y; L=math.hypot(dx,dy); dx,dy=dx/L,dy/L
        n = (-dy,dx); off = max(t/2,0)+0.06
        sa = find_space(spaces,(at[0]+n[0]*off, at[1]+n[1]*off))
        sb = find_space(spaces,(at[0]-n[0]*off, at[1]-n[1]*off))
        ok=True
        for sgn in (1,-1):
            e=(at[0]+dx*sgn*w/2, at[1]+dy*sgn*w/2)
            for s2 in (1,-1):
                q=(e[0]+n[0]*s2*off, e[1]+n[1]*s2*off)
                s=find_space(spaces,q)
                if s is not sa and s is not sb: ok=False
        print(f"door {kind:8s} {at} w={w}: {name(sa)} <-> {name(sb)} {'OK' if ok else 'BLOCKED/EDGE'}")
    for s,(typ,unit) in labelled:
        if typ in ("living","bedroom","kitchen"):
            contact = s.boundary.intersection(facade_band.buffer(0.02)).length
            print(f"facade contact {typ}{unit}: {contact:.2f} m")
    # connectivity graph
    import collections
    idx = {id(s): i for i,(s,_) in enumerate(labelled)}
    adj = collections.defaultdict(set)
    for i in range(len(labelled)):
        for j in range(i+1, len(labelled)):
            si, li = labelled[i]; sj, lj = labelled[j]
            shared = si.boundary.intersection(sj.boundary).length
            if shared > 0.1:
                if li[1] != lj[1]:
                    print(f"LEAK (open boundary {shared:.2f}m): {li} <-> {lj}")
                adj[i].add(j); adj[j].add(i)
    for at,w,kind in DOORS:
        p = Point(at); best=None
        for path,t in WALLS:
            ls = LineString(path)
            if ls.distance(p) <= max(t/2,0.001)+0.02: best=(path,t,ls); break
        if best is None: continue
        path,t,ls = best
        pr = ls.project(p); eps=0.05
        p1 = ls.interpolate(max(pr-eps,0)); p2 = ls.interpolate(min(pr+eps,ls.length))
        dx,dy = p2.x-p1.x, p2.y-p1.y; L=math.hypot(dx,dy)
        n = (-dy/L,dx/L); off = max(t/2,0)+0.06
        sa = find_space(spaces,(at[0]+n[0]*off, at[1]+n[1]*off))
        sb = find_space(spaces,(at[0]-n[0]*off, at[1]-n[1]*off))
        if sa is not None and sb is not None and id(sa) in idx and id(sb) in idx:
            i,j = idx[id(sa)], idx[id(sb)]
            adj[i].add(j); adj[j].add(i)
            ui, uj = labelled[i][1][1], labelled[j][1][1]
            if kind == "entrance" and not ((ui is None) != (uj is None)):
                print("BAD ENTRANCE:", at, labelled[i][1], labelled[j][1])
            if kind == "room" and ui != uj:
                print("BAD ROOM DOOR (cross-unit):", at)
    start = next(i for i,(s,l) in enumerate(labelled) if l == ("corridor", None))
    seen = {start}; q=[start]
    while q:
        x=q.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); q.append(y)
    for i,(s,l) in enumerate(labelled):
        if i not in seen: print("UNREACHABLE:", l)
    # room counts
    for u in (0,1):
        cnt = sum(1 for s,(t,uu) in labelled if uu==u and t in ("living","bedroom")) + 0.5*sum(1 for s,(t,uu) in labelled if uu==u and t=="kitchen")
        print(f"unit {u} room count: {cnt}")

if __name__ == "__main__":
    main()
