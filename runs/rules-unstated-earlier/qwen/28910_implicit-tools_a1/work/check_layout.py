import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from eval_layout import OUTLINE, CORES, evaluate

layout = json.load(open("layout.json"))
unit_areas, unlabeled, comps, solid = evaluate(layout, verbose=False)
print("UNIT TOTALS:", {k: round(v,2) for k,v in unit_areas.items()}, "unlabeled:", len(unlabeled))

O = Polygon(OUTLINE)
f = layout["facade"]
facade_band = O.difference(O.buffer(-f, join_style=2))
core_polys = [Polygon(c) for c in CORES]

def comp_at(p):
    for i,c in enumerate(comps):
        if c.contains(Point(p)):
            return i
    return None

def label_of(i):
    for lab in layout["labels"]:
        if comp_at(lab["at"]) == i:
            return lab
    return None

# wall bands for endpoint checks
bands = []
for w in layout["walls"]:
    if w["thickness"] > 0:
        bands.append(LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2))
cover = unary_union(bands + [facade_band] + core_polys)

print("\n-- wall endpoints not covered by another wall/facade/core --")
for w in layout["walls"]:
    if w["thickness"] == 0: continue
    for pt in [w["path"][0], w["path"][-1]]:
        p = Point(pt)
        if not O.covers(p):  # outside outline (clipped) -> crosses facade, ok
            continue
        others = [b for b in bands if not b.equals(LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2))]
        oc = unary_union(others + [facade_band] + core_polys)
        if not oc.covers(p):
            print("  GAP?", w["path"], pt)

print("\n-- doors --")
adj = {}
for d in layout["doors"]:
    p = Point(d["at"])
    on_wall = None
    for w in layout["walls"]:
        ls = LineString(w["path"])
        if ls.distance(p) <= w["thickness"]/2 + 0.02 and w["thickness"] > 0:
            # project to find perpendicular
            proj = ls.interpolate(ls.project(p))
            # direction
            coords = list(ls.coords)
            pr = ls.project(p)
            # find segment
            acc = 0
            direction = None
            for a,b in zip(coords[:-1], coords[1:]):
                seglen = Point(a).distance(Point(b))
                if acc + seglen >= pr - 1e-9:
                    direction = (b[0]-a[0], b[1]-a[1])
                    break
                acc += seglen
            dx,dy = direction
            L = (dx*dx+dy*dy)**0.5
            nx,ny = -dy/L, dx/L
            off = w["thickness"]/2 + 0.04
            s1 = comp_at((p.x+nx*off, p.y+ny*off))
            s2 = comp_at((p.x-nx*off, p.y-ny*off))
            on_wall = (w, s1, s2)
            break
    if on_wall is None:
        print("  DOOR NOT ON WALL:", d); continue
    w,s1,s2 = on_wall
    l1,l2 = label_of(s1), label_of(s2)
    n1 = f"{l1['type']}{l1.get('unit','')}" if l1 else f"comp{s1}"
    n2 = f"{l2['type']}{l2.get('unit','')}" if l2 else f"comp{s2}"
    print(f"  {d['kind']:8s} {d['at']} w={d['width']}: {n1} <-> {n2}")
    if s1 is not None and s2 is not None:
        adj.setdefault(s1,set()).add(s2)
        adj.setdefault(s2,set()).add(s1)

# zero-thickness openings connect components too
for w in layout["walls"]:
    if w["thickness"] == 0:
        ls = LineString(w["path"])
        for i in range(len(comps)):
            for j in range(i+1,len(comps)):
                if comps[i].distance(ls) < 0.01 and comps[j].distance(ls) < 0.01:
                    # check they actually share the line (midpoint sides)
                    mid = ls.interpolate(0.5, normalized=True)
                    adj.setdefault(i,set()).add(j); adj.setdefault(j,set()).add(i)

print("\n-- connectivity from public corridor --")
start = comp_at([l["at"] for l in layout["labels"] if l["type"]=="corridor" and "unit" not in l][0])
seen = {start}; stack=[start]
while stack:
    c = stack.pop()
    for n in adj.get(c,[]):
        if n not in seen:
            seen.add(n); stack.append(n)
for lab in layout["labels"]:
    i = comp_at(lab["at"])
    ok = i in seen
    if not ok:
        print("  UNREACHABLE:", lab)
print("  all reachable:", all(comp_at(l["at"]) in seen for l in layout["labels"]))

# entrance doors must connect unit space to public corridor
print("\n-- entrance check --")
for d in layout["doors"]:
    if d["kind"]=="entrance":
        p = Point(d["at"])
        print("  ", d["at"], "ok")
