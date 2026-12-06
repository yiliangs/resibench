import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity
from geom import INPUT, to_grid, to_xy, outline, cores

# ---- tunable parameters (grid coords) ----
FAC = 0.25
TD = 0.25   # demising
TP = 0.15   # partition
TG = 0.20   # gallery walls

U0E = 15.0      # unit0 east demising (below lobby)
U0E_N = 14.54   # unit0 east demising (north, beside shaft3)
V_LOB_S = 4.8   # lobby south wall = unit3 north
V_LOB_N = 7.645 # lobby north wall (faces cores)
U_GW = 21.684   # gallery west wall
U_GE = 23.084   # gallery east wall
V_GAL_S = -3.5  # gallery south end (unit1 gains strip below)
V_SPLIT = 2.35  # unit1/unit2 split
# unit0 internal
V0_MID = 2.575  # living/kitchen/dining | bath/hall
U0_LK = 12.375  # living | kitchen/dining
V0_KD = -0.425  # kitchen | dining (open)
U0_BH = 11.275  # bath | hall
V0_BED = 6.075  # bath/hall | bedrooms
U0_B12 = 11.975 # bed1 | bed2
U0_B2E = 14.465 # bed2 east | hall strip
# unit3 internal
U3_M = 18.675   # west rooms | bedroom/hall
V3_SK = 0.075   # living/bedroom | kitchen/hall
V3_KB = 2.575   # kitchen | bath/storage
U3_BS = 17.575  # bath | storage
# unit2 internal
V2_LK = 7.075
U2_KB = 25.375
# unit1 internal
V1_LK = -0.425
U1_KB = 25.375

def walls_g():
    W = []
    # unit0 east demising (step at lobby north wall)
    W.append(([(U0E, -6.4), (U0E, V_LOB_N)], TD))
    W.append(([(U0E_N, V_LOB_N), (U0E_N, 11.1)], TD))
    # lobby north wall + step
    W.append(([(U0E_N, V_LOB_N), (U_GW, V_LOB_N)], TD))
    # lobby south wall (unit3 north)
    W.append(([(U0E, V_LOB_S), (U_GW, V_LOB_S)], TD))
    # gallery west / east
    W.append(([(U_GW, V_LOB_S), (U_GW, -5.7)], TG))
    W.append(([(U_GE, 11.1), (U_GE, V_GAL_S)], TG))
    # gallery south end (demising to unit1 strip)
    W.append(([(U_GW, V_GAL_S), (U_GE, V_GAL_S)], TD))
    # east split
    W.append(([(U_GE, V_SPLIT), (29.4, V_SPLIT)], TD))
    # unit0 internal
    W.append(([(8.5, V0_MID), (U0E, V0_MID)], TP))
    W.append(([(U0_LK, -6.4), (U0_LK, V0_MID)], TP))
    W.append(([(U0_LK, V0_KD), (U0E, V0_KD)], 0.0))
    W.append(([(U0_BH, V0_MID), (U0_BH, V0_BED)], TP))
    W.append(([(8.5, V0_BED), (U0_B2E, V0_BED)], TP))
    W.append(([(U0_B12, V0_BED), (U0_B12, 11.1)], TP))
    W.append(([(U0_B2E, V0_BED), (U0_B2E, V_LOB_N)], TP))
    # unit3 internal
    W.append(([(U3_M, V3_SK), (U_GW, V3_SK)], TP))
    W.append(([(U0E, V3_SK), (U3_M, V3_SK)], 0.0))
    W.append(([(U3_M, -6.4), (U3_M, V_LOB_S)], TP))
    W.append(([(U0E, V3_KB), (U3_M, V3_KB)], TP))
    W.append(([(U3_BS, V3_KB), (U3_BS, V_LOB_S)], TP))
    # unit2 internal
    W.append(([(U2_KB, V2_LK), (29.4, V2_LK)], TP))
    W.append(([(U_GE, V2_LK), (U2_KB, V2_LK)], 0.0))
    W.append(([(U2_KB, V2_LK), (U2_KB, 11.1)], TP))
    # unit1 internal
    W.append(([(U1_KB, V1_LK), (29.4, V1_LK)], TP))
    W.append(([(U_GE, V1_LK), (U1_KB, V1_LK)], 0.0))
    W.append(([(U1_KB, V1_LK), (U1_KB, V_SPLIT)], TP))
    return W

def labels_g():
    return [
        ((10.5, -2.0), "living", 0),
        ((13.5, -3.5), "kitchen", 0),
        ((13.5, 1.0), "dining", 0),
        ((13.0, 4.3), "corridor", 0),
        ((10.0, 4.3), "bathroom", 0),
        ((10.4, 8.4), "bedroom", 0),
        ((13.2, 8.6), "bedroom", 0),
        ((16.8, -3.0), "living", 3),
        ((20.1, -3.0), "bedroom", 3),
        ((16.8, 1.3), "kitchen", 3),
        ((16.5, 3.7), "bathroom", 3),
        ((18.1, 3.7), "storeroom", 3),
        ((20.1, 2.5), "corridor", 3),
        ((25.2, 4.8), "living", 2),
        ((24.2, 8.9), "kitchen", 2),
        ((26.5, 8.9), "bathroom", 2),
        ((25.4, -2.8), "living", 1),
        ((24.2, 0.7), "kitchen", 1),
        ((26.4, 0.7), "bathroom", 1),
        ((18.5, 6.3), "corridor", None),
    ]

def doors_g():
    return [
        ((U0E, 6.8), 1.0, "entrance"),
        ((20.0, V_LOB_S), 1.0, "entrance"),
        ((U_GE, 3.8), 1.0, "entrance"),
        ((U_GE, -1.5), 1.0, "entrance"),
        ((17.0, V_LOB_N), 1.0, "room"),   # stair
        ((20.6, V_LOB_N), 1.0, "room"),   # elevator
        # unit0
        ((11.8, V0_MID), 0.85, "room"),
        ((13.5, V0_MID), 0.85, "room"),
        ((U0_LK, -2.0), 0.85, "room"),
        ((U0_LK, 1.0), 0.85, "room"),
        ((U0_BH, 4.3), 0.8, "room"),
        ((11.6, V0_BED), 0.85, "room"),
        ((13.2, V0_BED), 0.85, "room"),
        # unit3
        ((20.0, V3_SK), 0.85, "room"),
        ((16.5, V3_KB), 0.8, "room"),
        ((U3_M, 3.7), 0.8, "room"),
        ((U3_M, 1.3), 0.85, "room"),   # kitchen-hall
        # unit2
        ((26.5, V2_LK), 0.8, "room"),
        # unit1
        ((26.4, V1_LK), 0.8, "room"),
    ]

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

def clip_path(path):
    ls = LineString([to_xy(p) for p in path])
    inter = ls.intersection(outline)
    if inter.is_empty:
        return [to_xy(p) for p in path]
    if inter.geom_type == "LineString":
        return list(inter.coords)
    if inter.geom_type == "MultiLineString":
        longest = max(inter.geoms, key=lambda g: g.length)
        return list(longest.coords)
    return [to_xy(p) for p in path]

def make_json():
    walls = [{"path": [r2(p) for p in clip_path(path)], "thickness": t} for path, t in walls_g()]
    labels = []
    for at, typ, unit in labels_g():
        d = {"at": r2(to_xy(at)), "type": typ}
        if unit is not None:
            d["unit"] = unit
        labels.append(d)
    doors = [{"at": r2(to_xy(at)), "width": w, "kind": k} for at, w, k in doors_g()]
    return {"facade": FAC, "walls": walls, "labels": labels, "doors": doors}

# ---------------- verifier ----------------
def components(geom):
    if geom.is_empty:
        return []
    if geom.geom_type == "Polygon":
        return [geom]
    if geom.geom_type == "MultiPolygon":
        return list(geom.geoms)
    if geom.geom_type == "GeometryCollection":
        out = []
        for g in geom.geoms:
            out += components(g)
        return out
    return []

def verify(doc, verbose=True):
    f = doc["facade"]
    facade_band = outline.difference(outline.buffer(-f, join_style=2))
    bands = [LineString(w["path"]).buffer(w["thickness"]/2.0, cap_style=2, join_style=2)
             for w in doc["walls"] if w["thickness"] > 0]
    wall_union = unary_union(bands)
    core_union = unary_union(cores)
    zero_lines = [LineString(w["path"]).buffer(0.01, cap_style=2)
                  for w in doc["walls"] if w["thickness"] == 0]
    solid = unary_union([facade_band, wall_union, core_union] + zero_lines)
    free = outline.difference(solid)
    regions = [r for r in components(free) if r.area > 0.05]
    assigned = {}
    for lab in doc["labels"]:
        pt = Point(lab["at"])
        hit = [i for i, r in enumerate(regions) if r.covers(pt)]
        if not hit:
            hit = [i for i, r in enumerate(regions) if r.distance(pt) < 1e-6]
        if not hit:
            print("LABEL NOT IN ANY REGION:", lab); continue
        assigned.setdefault(hit[0], []).append(lab)
    unit_area = {}
    room_report = []
    for i, r in enumerate(regions):
        labs = assigned.get(i, [])
        if not labs:
            room_report.append(("UNUSED", round(r.area, 2), round(r.centroid.x,2), round(r.centroid.y,2)))
            continue
        lab = labs[0]
        u = lab.get("unit")
        room_report.append((lab["type"], u, round(r.area, 2)))
        if u is not None:
            unit_area[u] = unit_area.get(u, 0) + r.area
    unused_area = sum(r.area for i, r in enumerate(regions) if i not in assigned)
    coverage = 1.0 - unused_area / outline.area
    def closed_region_of(pt):
        for i, r in enumerate(regions):
            if r.covers(pt):
                return i
        return None
    def door_sides(d):
        at = Point(d["at"])
        for w in doc["walls"]:
            ls = LineString(w["path"])
            if ls.distance(at) < 0.03 and w["thickness"] > 0:
                proj = ls.project(at)
                p1 = ls.interpolate(max(0, proj-0.05)); p2 = ls.interpolate(min(ls.length, proj+0.05))
                dx, dy = p2.x-p1.x, p2.y-p1.y
                n = math.hypot(dx, dy) or 1
                nx, ny = -dy/n, dx/n
                off = w["thickness"]/2.0 + 0.12
                a = closed_region_of(Point(at.x+nx*off, at.y+ny*off))
                b = closed_region_of(Point(at.x-nx*off, at.y-ny*off))
                return a, b
        return None, None
    import collections
    adj = collections.defaultdict(set)
    door_pairs = []
    for d in doc["doors"]:
        a, b = door_sides(d)
        if a is None or b is None:
            continue  # door to core (stair/elevator) - valid
        door_pairs.append((d, a, b))
        if a != b:
            adj[a].add(b); adj[b].add(a)
    for w in doc["walls"]:
        if w["thickness"] != 0:
            continue
        ls = LineString(w["path"])
        mid = ls.interpolate(0.5, normalized=True)
        p1 = ls.interpolate(0.45, normalized=True); p2 = ls.interpolate(0.55, normalized=True)
        dx, dy = p2.x-p1.x, p2.y-p1.y
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy/n, dx/n
        a = closed_region_of(Point(mid.x+nx*0.05, mid.y+ny*0.05))
        b = closed_region_of(Point(mid.x-nx*0.05, mid.y-ny*0.05))
        if a is not None and b is not None and a != b:
            adj[a].add(b); adj[b].add(a)
    pub = None
    for lab in doc["labels"]:
        if lab["type"] == "corridor" and "unit" not in lab:
            pub = closed_region_of(Point(lab["at"]))
    problems = []
    for u in range(INPUT["units"]):
        regs = set()
        for lab in doc["labels"]:
            if lab.get("unit") == u:
                rr = closed_region_of(Point(lab["at"]))
                if rr is not None:
                    regs.add(rr)
        if not regs:
            problems.append(f"unit {u}: no rooms"); continue
        start = next(iter(regs)); seen = {start}; stack = [start]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y in regs and y not in seen:
                    seen.add(y); stack.append(y)
        if seen != regs:
            problems.append(f"unit {u}: disconnected rooms {regs-seen}")
        ent = any(d["kind"] == "entrance" and pub in (a, b) and ({a, b} & regs)
                  for d, a, b in door_pairs)
        if not ent:
            problems.append(f"unit {u}: no entrance to public corridor")
    if verbose:
        print("=== rooms ===")
        for row in sorted(room_report, key=lambda x: str(x[0])):
            print("  ", row)
        print("=== unit net areas ===")
        for u in range(INPUT["units"]):
            tgt = INPUT["programme"][u]["net_area"]
            got = unit_area.get(u, 0)
            print(f"  unit {u}: {got:.2f}  target {tgt}  diff {100*(got-tgt)/tgt:+.1f}%")
        print(f"coverage {coverage*100:.2f}%  (need >=95)")
        print("problems:", problems if problems else "none")
    return unit_area, coverage, problems

if __name__ == "__main__":
    doc = make_json()
    verify(doc)
