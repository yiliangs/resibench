import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union
from shapely import affinity
from geom import INPUT, OUTLINE, CORES, to_frame
import build as B

lay = json.load(open("layout.json"))
inner, slab, parts, spaces, unl = B.convert(lay)
links = B.door_links(lay, parts)

# unique spaces by part index
uniq = {}
for s in spaces:
    if s is None:
        continue
    uniq.setdefault(s["idx"], s)
S = list(uniq.values())
print("spaces:", len(S), " unlabeled:", len(unl), round(sum(unl), 2))
lab = unary_union([s["poly"] for s in spaces if s])
unused = inner.difference(unary_union([lab, slab, unary_union(CORES)]))
print("coverage %.2f%%" % (100 * (1 - unused.area / OUTLINE.area)))

idx_of = {s["idx"]: i for i, s in enumerate(S)}

OB = OUTLINE.boundary
def facade_edges(p):
    segs = []
    cs = list(p.exterior.coords)
    for a, b in zip(cs[:-1], cs[1:]):
        ls = LineString([a, b])
        if ls.length < 0.02:
            continue
        if OB.distance(Point(a)) <= lay["facade"] + 0.06 and OB.distance(Point(b)) <= lay["facade"] + 0.06 and OB.distance(ls.interpolate(0.5, normalized=True)) <= lay["facade"] + 0.06:
            segs.append(ls)
    return unary_union(segs) if segs else LineString()

def name(i):
    s = S[i]
    return "%s/u%s" % (s["type"], s["unit"])


# connections
conn = {i: set() for i in range(len(S))}
for (touch, d, dv, n) in links:
    ids = [idx_of[t] for t in touch if t in idx_of]
    for i in ids:
        for j in ids:
            if i != j:
                conn[i].add(j)
    if len(ids) < 2:
        # maybe door to core / outside
        pass
# open connections across zero-thickness walls
for w in lay["walls"]:
    if w["thickness"] != 0:
        continue
    ls = LineString(w["path"])
    d = np.array(w["path"][1]) - np.array(w["path"][0])
    d = d / np.linalg.norm(d)
    n = np.array([-d[1], d[0]])
    for t in np.linspace(0.05, 0.95, 25):
        q = np.array(ls.interpolate(t, normalized=True).coords[0])
        probe = LineString([q - n * 0.05, q + n * 0.05])
        ids = [idx_of[i] for i, g in enumerate(parts) if i in idx_of and g.intersects(probe)]
        for i in ids:
            for j in ids:
                if i != j:
                    conn[i].add(j); conn[j].add(i)



print("\n--- doors ---")
for (touch, d, dv, n) in links:
    ids = [idx_of[t] for t in touch if t in idx_of]
    print("  %-8s %-9s at %s -> %s" % (d["kind"], d["width"], d["at"], [name(i) for i in ids]))

# open connections (zero thickness walls already split spaces; spaces touching without wall)
print("\n--- touching without wall (shared boundary) ---")
for i in range(len(S)):
    for j in range(i + 1, len(S)):
        shared = S[i]["poly"].boundary.intersection(S[j]["poly"].boundary)
        L = shared.length if hasattr(shared, "length") else 0
        if L > 0.05:
            print("  %s <-> %s  len %.2f" % (name(i), name(j), L))
            conn[i].add(j)
            conn[j].add(i)

# unit touching core / corridor
print("\n--- unit vs core adjacency ---")
for i, s in enumerate(S):
    if s["unit"] is None:
        continue
    for k, c in enumerate(CORES):
        sh = s["poly"].boundary.intersection(c.boundary.buffer(0.01))
        if getattr(sh, "length", 0) > 0.05:
            print("  UNIT TOUCHES CORE", name(i), k, round(sh.length, 2))

# entrance doors
print("\n--- entrance analysis ---")
ent = {}
for (touch, d, dv, n) in links:
    if d["kind"] != "entrance":
        continue
    ids = [idx_of[t] for t in touch if t in idx_of]
    p = Point(d["at"])
    oncore = [k for k, c in enumerate(CORES) if c.distance(p) < 0.3]
    print("  at", d["at"], "spaces", [name(i) for i in ids], "cores", oncore)
    for i in ids:
        u = S[i]["unit"]
        if u is not None:
            ent.setdefault(u, []).append(i)
for u in range(3):
    print("  unit", u, "entrances", len(ent.get(u, [])))

# connectivity per unit
print("\n--- unit connectivity ---")
for u in range(3):
    ids = [i for i, s in enumerate(S) if s["unit"] == u]
    seen = {ids[0]}
    stack = [ids[0]]
    while stack:
        x = stack.pop()
        for y in conn[x]:
            if y not in seen and S[y]["unit"] == u:
                seen.add(y)
                stack.append(y)
    print("  unit", u, "rooms", len(ids), "reachable", len(seen), "missing", [name(i) for i in ids if i not in seen])

# room programme
print("\n--- programme ---")
for u in range(3):
    rs = [s for s in S if s["unit"] == u]
    nbed = sum(1 for s in rs if s["type"] == "bedroom")
    nliv = sum(1 for s in rs if s["type"] == "living")
    nkit = sum(1 for s in rs if s["type"] == "kitchen")
    nbat = sum(1 for s in rs if s["type"] == "bathroom")
    cnt = nbed + nliv + 0.5 * nkit
    net = sum(s["poly"].area for s in rs if s["type"] != "balcony")
    tgt = INPUT["programme"][u]
    print("  unit %d rooms %.1f (want %.1f) net %.2f (want %d, %+.1f%%) bed %d liv %d kit %d bath %d" %
          (u, cnt, tgt["rooms"], net, tgt["net_area"], 100 * (net / tgt["net_area"] - 1), nbed, nliv, nkit, nbat))

# facade / glazing / proportion / angles
print("\n--- room checks ---")
ib = inner.boundary
for i, s in enumerate(S):
    p = s["poly"]
    ty = s["type"]
    if ty not in ("bedroom", "living", "kitchen", "bathroom"):
        continue
    fac = facade_edges(p)
    fl = getattr(fac, "length", 0)
    mrr = p.minimum_rotated_rectangle
    cs = list(mrr.exterior.coords)
    e = [np.linalg.norm(np.array(cs[k + 1]) - np.array(cs[k])) for k in range(4)]
    short, long = min(e[:2]), max(e[:2])
    fill = p.area / mrr.area
    # interior angles
    rc = list(p.exterior.coords)
    if rc[0] == rc[-1]:
        rc = rc[:-1]
    ang = []
    for k in range(len(rc)):
        a = np.array(rc[k - 1]) - np.array(rc[k])
        b = np.array(rc[(k + 1) % len(rc)]) - np.array(rc[k])
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        if la < 0.05 or lb < 0.05:
            continue
        c = np.clip(a @ b / (la * lb), -1, 1)
        ang.append(math.degrees(math.acos(c)))
    minang = min(ang) if ang else 180
    flag = ""
    if ty in ("bedroom", "living"):
        if p.area < 10:
            flag += " AREA<10"
        if fl < 1.0:
            flag += " NOFACADE"
        if fl * 1.4 < p.area / 10:
            flag += " GLAZING"
        if short / long < 0.37:
            flag += " PROPORTION"
    if ty == "kitchen":
        if p.area < 3.2:
            flag += " KIT<3.2"
        if fill < 0.759:
            flag += " KITFILL %.3f" % fill
    if ty == "bathroom" and p.area < 1.2:
        flag += " BATH<1.2"
    if ty in ("bedroom", "living", "kitchen") and minang < 45:
        flag += " ANGLE %.1f" % minang
    print("  %-16s area %6.2f fac %5.2f short/long %.2f fill %.2f minang %5.1f%s" %
          (name(i), p.area, fl, short / long, fill, minang, flag))

# daylight reach
print("\n--- daylight ---")
for i, s in enumerate(S):
    if s["type"] not in ("bedroom", "living"):
        continue
    p = s["poly"]
    fac = facade_edges(p)
    if getattr(fac, "length", 0) == 0:
        print("  no facade", name(i))
        continue
    minx, miny, maxx, maxy = p.bounds
    n = 40
    good = 0
    tot = 0
    for xx in np.linspace(minx, maxx, n):
        for yy in np.linspace(miny, maxy, n):
            q = Point(xx, yy)
            if not p.contains(q):
                continue
            tot += 1
            ok = False
            for g in (fac.geoms if hasattr(fac, "geoms") else [fac]):
                if g.length < 0.05:
                    continue
                # sample points along facade edge
                for t in np.linspace(0, 1, 12):
                    fp = g.interpolate(t, normalized=True)
                    if fp.distance(q) <= 6.0 and p.contains(LineString([q, fp])):
                        ok = True
                        break
                if ok:
                    break
            if ok:
                good += 1
    print("  %-16s daylight %.2f" % (name(i), good / max(tot, 1)))

# living pinch
print("\n--- living pinch ---")
for i, s in enumerate(S):
    if s["type"] != "living":
        continue
    er = s["poly"].buffer(-0.75)
    gs = [g.area for g in (er.geoms if hasattr(er, "geoms") else [er]) if g.area > 4]
    print("  %-16s parts>4m2: %d" % (name(i), len(gs)))

# corridor 1.2 disc
print("\n--- corridor disc ---")
for i, s in enumerate(S):
    if s["unit"] is not None:
        continue
    er = s["poly"].buffer(-0.6)
    print("  public corridor eroded area %.2f, parts %d" % (er.area, len(er.geoms) if hasattr(er, "geoms") else (0 if er.is_empty else 1)))
    for k, c in enumerate(CORES):
        if INPUT["cores"][k]["type"] == "staircase":
            print("   touches stair:", s["poly"].boundary.intersection(c.boundary.buffer(0.01)).length)
