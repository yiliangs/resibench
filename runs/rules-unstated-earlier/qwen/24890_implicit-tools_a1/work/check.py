import json, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import get_parts

INPUT = {"outline": [[0.21, 20.22], [7.68, 20.22], [7.68, 20.97], [7.83, 20.97], [7.83, 20.07], [7.8, 20.07], [7.8, 16.92], [16.47, 16.92], [16.47, 15.24], [17.37, 15.24], [17.37, 15.04], [16.64, 15.04], [16.64, 5.63], [16.65, 5.63], [16.65, 0.16], [16.5, 0.16], [16.5, 0.0], [16.32, 0.0], [16.32, 0.31], [15.35, 0.31], [15.35, 0.0], [15.16, 0.0], [15.16, 0.31], [10.4, 0.31], [10.4, 0.16], [0.0, 0.16], [0.0, 20.91], [0.21, 20.91]],
 "cores": [{"type": "shaft", "polygon": [[13.47, 7.01], [11.61, 7.01], [11.61, 8.19], [13.47, 8.19]]}, {"type": "elevator", "polygon": [[14.9, 7.47], [14.96, 7.47], [14.96, 7.62], [15.33, 7.62], [15.33, 7.58], [15.72, 7.58], [15.72, 7.47], [15.98, 7.47], [15.98, 6.09], [15.72, 6.09], [15.72, 5.95], [14.96, 5.95], [14.96, 6.1], [14.9, 6.1]]}, {"type": "staircase", "polygon": [[13.57, 6.91], [13.57, 8.28], [14.66, 8.28], [14.66, 5.95], [14.65, 5.95], [14.65, 5.83], [11.55, 5.83], [11.55, 6.91]]}],
 "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 74}, {"unit_index": 1, "rooms": 5.5, "net_area": 121}]}

def core_poly(c):
    p = c["polygon"]
    if isinstance(p, dict):
        return Polygon(p["exterior"], p.get("holes", []))
    return Polygon(p)

def wall_solid(w):
    t = w["thickness"]
    ls = LineString(w["path"])
    if t <= 0:
        return ls.buffer(0.001, cap_style=2, join_style=2)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def door_cut(d, walls):
    # find wall whose centreline passes near d['at']; orient opening along wall
    at = Point(d["at"])
    best = None; bestd = 1e9
    for w in walls:
        ls = LineString(w["path"])
        dd = ls.distance(at)
        if dd < bestd:
            bestd = dd; best = w
    if best is None or bestd > 0.2:
        return None
    ls = LineString(best["path"])
    # local direction: project point, get tangent
    pr = ls.project(at)
    p0 = ls.interpolate(max(0, pr-0.05)); p1 = ls.interpolate(min(ls.length, pr+0.05))
    dx, dy = p1.x-p0.x, p1.y-p0.y
    L = (dx*dx+dy*dy)**0.5 or 1
    dx, dy = dx/L, dy/L
    # opening rectangle: width along wall, depth across wall (thickness+margin)
    t = max(best["thickness"], 0.05) + 0.3
    hw = d["width"]/2.0
    cx, cy = at.x, at.y
    # corners
    ax, ay = dx*hw, dy*hw
    nx, ny = -dy*t/2, dx*t/2
    pts = [(cx-ax-nx, cy-ay-ny),(cx+ax-nx, cy+ay-ny),(cx+ax+nx, cy+ay+ny),(cx-ax+nx, cy-ay+ny)]
    return Polygon(pts)

def analyze(layout, verbose=True):
    outline = Polygon(INPUT["outline"])
    facade = layout["facade"]
    interior = outline.buffer(-facade, join_style=2)
    walls = layout["walls"]
    solids = unary_union([wall_solid(w) for w in walls])
    cores = unary_union([core_poly(c) for c in INPUT["cores"]])
    free = interior.difference(solids).difference(cores)
    parts = [g for g in get_parts(free) if g.area > 0.02]
    # assign labels
    labels = layout["labels"]
    rooms = []
    for g in parts:
        lab = None
        for l in labels:
            if g.covers(Point(l["at"])):
                lab = l; break
        rooms.append((g, lab))
    unit_area = {}
    unlabeled = 0.0
    for g, lab in rooms:
        if lab is None:
            unlabeled += g.area
        else:
            u = lab.get("unit", "public")
            unit_area[u] = unit_area.get(u, 0) + g.area
    if verbose:
        print("facade", facade, "interior area", round(interior.area,2))
        for u in sorted(unit_area, key=str):
            print("unit", u, "net", round(unit_area[u],2))
        print("unlabeled/unused area", round(unlabeled,2))
        print("num spaces", len(parts))
        for g, lab in rooms:
            tag = (lab["type"]+("/"+str(lab["unit"]) if "unit" in lab else "/pub")) if lab else "UNUSED"
            print(f"  {tag:18s} {g.area:7.2f}  centroid {g.centroid.x:.2f},{g.centroid.y:.2f}")
    # connectivity with doors cut; zero-thickness (open plan) walls do not block
    solid_walls = [w for w in walls if w["thickness"] > 0]
    solids_pos = unary_union([wall_solid(w) for w in solid_walls])
    cuts = [door_cut(d, walls) for d in layout["doors"]]
    cuts = [c for c in cuts if c]
    sol2 = solids_pos.difference(unary_union(cuts)) if cuts else solids_pos
    free2 = interior.difference(sol2).difference(cores)
    parts2 = [g for g in get_parts(free2) if g.area > 0.02]
    # find public corridor / stair component
    def comp_of(pt):
        for g in parts2:
            if g.covers(Point(pt)):
                return g
        return None
    # public seed: a corridor label without unit
    pubseed = None
    for l in labels:
        if l["type"]=="corridor" and "unit" not in l:
            pubseed = l["at"]; break
    pubcomp = comp_of(pubseed) if pubseed else None
    if verbose:
        print("connectivity (doors open):")
        bad = []
        for g, lab in rooms:
            if lab is None: continue
            # find this room in parts2 (may merge)
            c = comp_of(lab["at"])
            ok = (pubcomp is not None and c is not None and c.equals(pubcomp)) or (c is not None and pubcomp is not None and c.intersects(pubcomp))
            # better: same component
            same = (c is pubcomp) or (c is not None and pubcomp is not None and c.equals(pubcomp))
            if not same:
                bad.append((lab, g.area))
        for lab, a in bad:
            print("  NOT reachable:", lab, round(a,2))
        if not bad:
            print("  all labeled rooms reachable from public corridor")
    return unit_area, unlabeled, rooms

if __name__ == "__main__":
    layout = json.load(open(sys.argv[1] if len(sys.argv)>1 else "layout.json"))
    analyze(layout)
