import json, math, sys
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
from check import INPUT, analyse, wall_poly, core_poly

layout = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "layout.json"))
parts, out, interior, cores, walls = analyse(layout, verbose=False)

spaces = []
for p, hits in out:
    if len(hits) == 1:
        l = layout["labels"][hits[0]]
        spaces.append((p, l))
    else:
        print("!! space with", len(hits), "labels", p.bounds)

def name(l):
    return f"{l['type']}#{l.get('unit','pub')}"

def find(pt):
    for i, (p, l) in enumerate(spaces):
        if p.contains(pt):
            return i
    return None

def wall_at(pt):
    best = None
    for w in layout["walls"]:
        ls = LineString(w["path"])
        d = ls.distance(pt)
        t = w["thickness"]
        if d <= t / 2 + 0.02:
            if best is None or d < best[0]:
                best = (d, w, ls)
    return best

def local_dir(ls, pt):
    # direction of the segment nearest pt
    coords = list(ls.coords)
    bestd, bestdir = 1e9, None
    for a, b in zip(coords[:-1], coords[1:]):
        seg = LineString([a, b])
        d = seg.distance(pt)
        if d < bestd:
            bestd = d
            v = (b[0] - a[0], b[1] - a[1])
            n = math.hypot(*v)
            bestdir = (v[0] / n, v[1] / n)
    return bestdir

edges = set()
def link(i, j, why):
    if i is None or j is None or i == j:
        return
    edges.add((min(i, j), max(i, j)))

print("=== doors ===")
for d in layout["doors"]:
    pt = Point(d["at"])
    w = wall_at(pt)
    if w is None:
        print("!! door not on any wall:", d)
        continue
    _, wl, ls = w
    t = wl["thickness"]
    dx, dy = local_dir(ls, pt)
    nx, ny = -dy, dx
    off = t / 2 + 0.06
    half = d["width"] / 2
    # sample along the opening on both sides
    sideA, sideB = set(), set()
    for s in (-half + 0.03, 0.0, half - 0.03):
        cx, cy = d["at"][0] + dx * s, d["at"][1] + dy * s
        sideA.add(find(Point(cx + nx * off, cy + ny * off)))
        sideB.add(find(Point(cx - nx * off, cy - ny * off)))
    ok = len(sideA) == 1 and len(sideB) == 1 and None not in sideA | sideB
    a, b = list(sideA)[0] if len(sideA) == 1 else None, list(sideB)[0] if len(sideB) == 1 else None
    na = name(spaces[a][1]) if a is not None else str(sideA)
    nb = name(spaces[b][1]) if b is not None else str(sideB)
    print(f"{'ok ' if ok else '!! '}door {d['at']} w{d['width']} {d['kind']:8s} t={t} : {na} <-> {nb}")
    if ok:
        link(a, b, d)
    # opening must stay inside the wall band
    e1 = Point(d["at"][0] + dx * half, d["at"][1] + dy * half)
    e2 = Point(d["at"][0] - dx * half, d["at"][1] - dy * half)
    wp = wall_poly(wl)
    if not (wp.buffer(0.02).contains(e1) and wp.buffer(0.02).contains(e2)):
        print("   !! opening extends past wall end")

print("=== open (zero thickness) connections ===")
for wl in layout["walls"]:
    if wl["thickness"] > 0:
        continue
    ls = LineString(wl["path"])
    n = max(2, int(ls.length / 0.2))
    found = set()
    for k in range(n + 1):
        pt = ls.interpolate(k / n, normalized=True)
        dx, dy = local_dir(ls, pt)
        nx, ny = -dy, dx
        i = find(Point(pt.x + nx * 0.03, pt.y + ny * 0.03))
        j = find(Point(pt.x - nx * 0.03, pt.y - ny * 0.03))
        if i is not None and j is not None and i != j:
            found.add((min(i, j), max(i, j)))
    for i, j in found:
        print("open:", name(spaces[i][1]), "<->", name(spaces[j][1]))
        edges.add((i, j))

adj = {i: set() for i in range(len(spaces))}
for i, j in edges:
    adj[i].add(j); adj[j].add(i)

print("=== reachability ===")
def bfs(start):
    seen = {start}; stack = [start]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v); stack.append(v)
    return seen

# public corridor node
pub = [i for i, (p, l) in enumerate(spaces) if l["type"] == "corridor" and l.get("unit") is None]
reach = bfs(pub[0])
for i, (p, l) in enumerate(spaces):
    if i not in reach:
        print("!! unreachable from public corridor:", name(l), p.bounds)
print("all spaces reachable from public corridor:", len(reach) == len(spaces))

print("=== cross-unit adjacency (must be entrance only) ===")
for i, j in sorted(edges):
    a, b = spaces[i][1], spaces[j][1]
    ua, ub = a.get("unit"), b.get("unit")
    if ua != ub:
        print("cross:", name(a), "<->", name(b))

print("=== room sizes ===")
for p, l in sorted(spaces, key=lambda s: (str(s[1].get('unit')), s[1]['type'])):
    print(f"{name(l):16s} {p.area:6.2f}  bounds {tuple(round(v,2) for v in p.bounds)}")

print("=== facade contact (windows) ===")
facade_band = Polygon(INPUT["outline"]).difference(interior)
for p, l in spaces:
    touch = p.boundary.intersection(facade_band.boundary).length
    print(f"{name(l):16s} facade frontage {touch:5.2f} m")
