import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from build import OUTLINE, CORES, PROGRAM, PLATE, THETA

lay = json.load(open('/home/agent/work/layout.json'))
F = lay["facade"]
P = Polygon(OUTLINE)
inner = P.buffer(-F, join_style=2)
facade_band = P.difference(inner)

def wall_solid(w):
    t = w["thickness"]
    if t <= 0: return None
    return LineString(w["path"]).buffer(t/2, cap_style=2, join_style=2, mitre_limit=10)

solids = [wall_solid(w) for w in lay["walls"] if w["thickness"] > 0]
zero_lines = [LineString(w["path"]) for w in lay["walls"] if w["thickness"] <= 0]
cores = unary_union([Polygon(c) for c in CORES])
wallregion = unary_union([s for s in solids if s])
blocked = unary_union([facade_band, wallregion, cores])
free = P.difference(blocked)
for zl in zero_lines:
    free = free.difference(zl.buffer(0.0015, cap_style=2))
polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
polys = [p for p in polys if p.area > 0.02]

# assign labels
rooms = []
unused = []
for p in polys:
    lab = None
    for l in lay["labels"]:
        if p.contains(Point(l["at"])):
            lab = l; break
    if lab:
        rooms.append({"poly": p, "type": lab["type"], "unit": lab.get("unit"), "at": lab["at"]})
    else:
        unused.append(p)

def side_rooms(pt, perp, dist):
    res = []
    for sgn in (1, -1):
        q = Point(pt[0] + sgn*perp[0]*dist, pt[1] + sgn*perp[1]*dist)
        for r in rooms:
            if r["poly"].contains(q):
                res.append(r); break
        else:
            res.append(None)
    return res

# door graph
edges = []
door_info = []
for d in lay["doors"]:
    at = d["at"]; best = None; bd = 1e9
    for w in lay["walls"]:
        ls = LineString(w["path"]); dist = ls.distance(Point(at))
        if dist < bd: bd = dist; best = w
    ls = LineString(best["path"])
    # direction at nearest segment
    proj = ls.project(Point(at))
    p1 = ls.interpolate(max(0, proj-0.05)); p2 = ls.interpolate(min(ls.length, proj+0.05))
    dx, dy = p2.x-p1.x, p2.y-p1.y; n = math.hypot(dx, dy) or 1
    dirv = (dx/n, dy/n); perp = (-dirv[1], dirv[0])
    t = max(best["thickness"], 0.12)
    a, b = side_rooms(at, perp, t/2 + 0.06)
    door_info.append((d, a, b, dirv))
    if a and b: edges.append((a, b))
# zero-wall open connections
for zl in zero_lines:
    for i in range(len(rooms)):
        for j in range(i+1, len(rooms)):
            if rooms[i]["poly"].distance(zl) < 0.02 and rooms[j]["poly"].distance(zl) < 0.02:
                if rooms[i]["poly"].distance(rooms[j]["poly"]) < 0.03:
                    edges.append((rooms[i], rooms[j]))

def connected(unit):
    rs = [r for r in rooms if r["unit"] == unit]
    if not rs: return False
    adj = {id(r): set() for r in rs}
    for a, b in edges:
        if a["unit"] == unit and b["unit"] == unit:
            adj[id(a)].add(id(b)); adj[id(b)].add(id(a))
    seen = {id(rs[0])}; stack = [rs[0]]
    while stack:
        x = stack.pop()
        for y in adj[id(x)]:
            if y not in seen: seen.add(y); stack.append(next(r for r in rs if id(r) == y))
    return len(seen) == len(rs)

def mrr(p):
    r = p.minimum_rotated_rectangle
    c = list(r.exterior.coords)
    e = [math.dist(c[i], c[i+1]) for i in range(4)]
    return min(e[0], e[1]), max(e[0], e[1])

def facade_len(p):
    inner_b = inner.boundary
    tot = 0
    cs = list(p.exterior.coords)
    for i in range(len(cs)-1):
        a = Point(cs[i]); b = Point(cs[i+1]); m = Point((cs[i][0]+cs[i+1][0])/2, (cs[i][1]+cs[i+1][1])/2)
        if inner_b.distance(m) < 0.06:
            tot += math.dist(cs[i], cs[i+1])
    return tot

def angles(p):
    cs = list(p.exterior.coords)[:-1]; n = len(cs); out = []
    for i in range(n):
        a = np.array(cs[(i-1)%n]); b = np.array(cs[i]); c = np.array(cs[(i+1)%n])
        v1 = a-b; v2 = c-b
        ang = math.degrees(math.acos(np.clip(np.dot(v1, v2)/np.linalg.norm(v1)/np.linalg.norm(v2), -1, 1)))
        out.append(ang)
    return out

print("=== ROOMS ===")
units = {}
for r in sorted(rooms, key=lambda r: (str(r["unit"]), r["type"])):
    p = r["poly"]; s, l = mrr(p); fl = facade_len(p)
    print(f"u{r['unit']} {r['type']:10s} area={p.area:6.2f} mrr={s:.2f}x{l:.2f} ratio={s/l:.2f} facade={fl:.2f}")
    units.setdefault(r["unit"], []).append(r)
print("unused pieces:", [(round(p.area,2)) for p in unused], "total", round(sum(p.area for p in unused),2))
cov = unary_union([r["poly"] for r in rooms] + [cores, wallregion, facade_band]).area
print(f"coverage = {cov/PLATE*100:.2f}%  (need >=95)")

print("=== PROGRAMME ===")
for pr in PROGRAM:
    u = pr["unit_index"]; rs = units.get(u, [])
    net = sum(r["poly"].area for r in rs if r["type"] != "balcony")
    nbed = sum(r["type"] == "bedroom" for r in rs); nliv = sum(r["type"] == "living" for r in rs)
    nkit = sum(r["type"] == "kitchen" for r in rs); nbath = sum(r["type"] == "bathroom" for r in rs)
    count = nbed + nliv + 0.5*nkit
    ok = abs(net - pr["net_area"]) <= 0.10*pr["net_area"] and count == pr["rooms"] and nbath >= 1 and nkit >= 1 and nliv >= 1
    print(f"unit{u}: net={net:.2f} target={pr['net_area']} rooms={count} (need {pr['rooms']}) bed={nbed} bath={nbath} kit={nkit} liv={nliv} -> {'OK' if ok else 'FAIL'}")
    print(f"   connected={connected(u)}")

print("=== ENTRANCES ===")
for d, a, b, dirv in door_info:
    if d["kind"] == "entrance":
        au = a["unit"] if a else None; bu = b["unit"] if b else None
        print(f"entrance at {d['at']} width {d['width']} sides units {au}/{bu} types {a['type'] if a else None}/{b['type'] if b else None}")

print("=== CODE CHECKS ===")
for r in rooms:
    p = r["poly"]; t = r["type"]
    if t in ("bedroom", "living"):
        if p.area < 10: print(f"FAIL min10: u{r['unit']} {t} {p.area:.2f}")
        if facade_len(p) < 1.0: print(f"FAIL window: u{r['unit']} {t} facade {facade_len(p):.2f}")
        s, l = mrr(p)
        if s < 0.37*l: print(f"FAIL proportion: u{r['unit']} {t} {s:.2f}/{l:.2f}")
        if facade_len(p)*1.4 < p.area/10: print(f"FAIL glazing: u{r['unit']} {t}")
        if min(angles(p)) < 45: print(f"FAIL angle: u{r['unit']} {t} {min(angles(p)):.1f}")
    if t == "kitchen":
        if p.area < 3.2: print(f"FAIL kitchen area u{r['unit']} {p.area:.2f}")
        s, l = mrr(p)
        if p.area < 0.759*s*l: print(f"FAIL kitchen fill u{r['unit']} {p.area/(s*l):.2f}")
        if min(angles(p)) < 45: print(f"FAIL kitchen angle u{r['unit']}")
    if t == "bathroom" and p.area < 1.2: print(f"FAIL bath area u{r['unit']} {p.area:.2f}")

for u, rs in units.items():
    baths = [r for r in rs if r["type"] == "bathroom"]
    if baths:
        big = max(baths, key=lambda r: r["poly"].area); s, l = mrr(big["poly"])
        if s < 1.26: print(f"FAIL bath width u{u} {s:.2f}")
    beds = [r for r in rs if r["type"] == "bedroom"]
    nbed = len(beds)
    if nbed >= 3 and len(baths) < 2: print(f"FAIL bath count u{u}")
    if beds:
        sb = min(r["poly"].area for r in beds)
        for r in rs:
            if r["type"] == "storeroom" and r["poly"].area > 0.72*sb:
                print(f"FAIL storage u{u} {r['poly'].area:.2f} > {0.72*sb:.2f}")
    livs = [r for r in rs if r["type"] == "living"]
    kits = [r for r in rs if r["type"] == "kitchen"]
    if livs and kits:
        if max(k["poly"].area for k in kits) > max(l["poly"].area for l in livs):
            print(f"FAIL kitchen>living u{u}")

# demising: different units touching
for i in range(len(rooms)):
    for j in range(i+1, len(rooms)):
        a, b = rooms[i], rooms[j]
        if a["unit"] != b["unit"] and a["unit"] is not None and b["unit"] is not None:
            if a["poly"].distance(b["poly"]) < 0.02:
                print(f"FAIL demising touch u{a['unit']}/u{b['unit']}")
# unit touching core without wall
for r in rooms:
    if r["unit"] is not None and r["poly"].distance(cores) < 0.02:
        print(f"FAIL unit-core touch u{r['unit']} {r['type']}")

# corridor share
pub = sum(r["poly"].area for r in rooms if r["type"] == "corridor" and r["unit"] is None)
print(f"public corridor share = {pub/PLATE*100:.2f}% (need <=8.7)")

# angle regularity global share
def main_dir_share():
    tot = 0; good = 0
    for r in rooms:
        if r["unit"] is None: continue
        cs = list(r["poly"].exterior.coords)
        for i in range(len(cs)-1):
            seg = math.dist(cs[i], cs[i+1])
            if seg <= 0.5: continue
            tot += seg
            ang = math.degrees(math.atan2(cs[i+1][1]-cs[i][1], cs[i+1][0]-cs[i][0])) % 90
            if min(abs(ang-THETA%90), 90-abs(ang-THETA%90)) < 2: good += seg
    return good/tot if tot else 1
print(f"parallel edge share = {main_dir_share()*100:.1f}% (need >=73.2)")

print("=== CIRCULATION (25/26/31) ===")
PUB = {"corridor", "living", "dining"}
for u, rs in units.items():
    adj = {id(r): set() for r in rs}
    for a, b in edges:
        if a["unit"] == u and b["unit"] == u:
            adj[id(a)].add(id(b)); adj[id(b)].add(id(a))
    ent = [r for r in rs if any(d["kind"] == "entrance" and (a is r or b is r) for d, a, b, _ in door_info)]
    if not ent: print(f"FAIL no entrance room u{u}"); continue
    start = ent[0]
    if start["type"] not in PUB: print(f"FAIL entrance not public u{u} {start['type']}")
    # BFS through public rooms only
    seen = {id(start)}; stack = [start]
    while stack:
        x = stack.pop()
        for yid in adj[id(x)]:
            y = next(r for r in rs if id(r) == yid)
            if y["type"] in PUB and yid not in seen:
                seen.add(yid); stack.append(y)
    for r in rs:
        if r["type"] in ("balcony", "storeroom"): continue
        if r["type"] in PUB:
            if id(r) not in seen: print(f"FAIL public room not pub-reached u{u} {r['type']}")
        else:
            ok = any(id(n) in seen for n in [next(rr for rr in rs if id(rr) == yid) for yid in adj[id(r)]] if n["type"] in PUB)
            if not ok: print(f"FAIL private room not via public u{u} {r['type']}")
    # bedroom entry
    for r in rs:
        if r["type"] != "bedroom": continue
        for yid in adj[id(r)]:
            y = next(rr for rr in rs if id(rr) == yid)
            if y["type"] not in PUB and y["type"] not in ("bathroom", "storeroom", "balcony"):
                print(f"FAIL bedroom entry u{u} -> {y['type']}")
print("=== done ===")
