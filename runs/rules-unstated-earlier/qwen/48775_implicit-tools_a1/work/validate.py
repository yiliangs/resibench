import math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from check import compute_rooms, wall_band

def nearest_on_polyline(pt, path):
    best = None
    for i in range(len(path)-1):
        a, b = path[i], path[i+1]
        ax, ay = a; bx, by = b
        dx, dy = bx-ax, by-ay
        L2 = dx*dx+dy*dy
        if L2 == 0:
            continue
        t = ((pt[0]-ax)*dx + (pt[1]-ay)*dy)/L2
        t = max(0, min(1, t))
        cx, cy = ax+t*dx, ay+t*dy
        d = math.hypot(pt[0]-cx, pt[1]-cy)
        if best is None or d < best[0]:
            best = (d, (cx, cy), (dx, dy), L2**0.5)
    return best

def room_at(parts, p):
    pt = Point(p)
    for i, r in enumerate(parts):
        if r.covers(pt):
            return i
    return None

def validate(outline, facade, walls, cores, labels, doors):
    parts = compute_rooms(outline, facade, walls, cores)
    # map label -> region index
    lab_of = {}
    region_label = {}
    for lab in labels:
        idx = room_at(parts, lab["at"])
        if idx is None:
            print("  LABEL NOT IN ROOM:", lab); continue
        region_label[idx] = lab
    print("== DOORS ==")
    adj = {i: set() for i in range(len(parts))}
    for dr in doors:
        P = dr["at"]
        # find wall
        bestw = None
        for w in walls:
            r = nearest_on_polyline(P, w["path"])
            if r is None: continue
            d = r[0]
            tol = w["thickness"]/2.0 + 0.02
            if d <= tol and (bestw is None or d < bestw[0]):
                bestw = (d, w, r)
        if bestw is None:
            print(f"  DOOR NOT ON WALL: {dr}")
            continue
        d, w, r = bestw
        cx, cy = r[1]; dx, dy = r[2]; L = r[3]
        tx, ty = dx/L, dy/L
        nx, ny = -ty, tx
        off = w["thickness"]/2.0 + 0.06
        if w["thickness"] == 0:
            off = 0.06
        p1 = (cx+nx*off, cy+ny*off)
        p2 = (cx-nx*off, cy-ny*off)
        i1 = room_at(parts, p1)
        i2 = room_at(parts, p2)
        l1 = region_label.get(i1)
        l2 = region_label.get(i2)
        n1 = f"{l1['type']}(u{l1.get('unit')})" if l1 else ("UNLABELED" if i1 is not None else "outside")
        n2 = f"{l2['type']}(u{l2.get('unit')})" if l2 else ("UNLABELED" if i2 is not None else "outside")
        ok = i1 is not None and i2 is not None and i1 != i2
        if i1 is not None and i2 is not None:
            adj[i1].add(i2); adj[i2].add(i1)
        flag = "" if ok else "  <-- BAD"
        print(f"  {dr['kind']:8s} {n1:22s} <-> {n2:22s}{flag}")
    # reachability from public corridor
    print("== REACHABILITY ==")
    pub = [i for i, l in region_label.items() if l["type"] == "corridor" and l.get("unit") is None]
    seen = set(pub)
    stack = list(pub)
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); stack.append(y)
    for i, l in region_label.items():
        if i not in seen:
            print(f"  UNREACHABLE: {l['type']} unit={l.get('unit')}")
    # room counts
    print("== ROOM COUNTS ==")
    cnt = {}
    for l in labels:
        u = l.get("unit")
        if u is None: continue
        t = l["type"]
        val = 0.5 if t == "kitchen" else (1.0 if t in ("living", "bedroom") else 0.0)
        cnt[u] = cnt.get(u, 0.0) + val
    print("  ", cnt)
    return parts, region_label, adj
