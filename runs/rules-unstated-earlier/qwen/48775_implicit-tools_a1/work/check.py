import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, GeometryCollection
from shapely.ops import unary_union, split, polygonize
from shapely import get_parts

def wall_band(path, t):
    if t <= 0:
        return None
    ls = LineString(path)
    return ls.buffer(t/2.0, cap_style=2, join_style=2, resolution=16)

def compute_rooms(outline, facade, walls, cores):
    poly = Polygon(outline)
    interior = poly.buffer(-facade, join_style=2)
    solids = []
    for c in cores:
        cp = c["polygon"]
        if isinstance(cp, dict):
            solids.append(Polygon(cp["exterior"], cp.get("holes", [])))
        else:
            solids.append(Polygon(cp))
    zero_lines = []
    for w in walls:
        b = wall_band(w["path"], w["thickness"])
        if b is not None:
            solids.append(b)
        else:
            zero_lines.append(LineString(w["path"]))
    free = interior
    if solids:
        free = free.difference(unary_union(solids))
    # split by zero-thickness walls
    parts = list(get_parts(free)) if free.geom_type == 'MultiPolygon' else [free]
    for zl in zero_lines:
        newparts = []
        for p in parts:
            if p.intersects(zl):
                try:
                    r = split(p, zl)
                    newparts.extend(list(get_parts(r)))
                except Exception:
                    newparts.append(p)
            else:
                newparts.append(p)
        parts = newparts
    parts = [p for p in parts if p.area > 1e-6]
    return parts

def assign(outline, facade, walls, cores, labels, doors=None, verbose=True):
    parts = compute_rooms(outline, facade, walls, cores)
    units = {}
    used = [False]*len(parts)
    rows = []
    for lab in labels:
        pt = Point(lab["at"])
        found = None
        for i, p in enumerate(parts):
            if p.covers(pt):
                found = i
                break
        if found is None:
            # nearest
            dists = [(p.distance(pt), i) for i, p in enumerate(parts)]
            dists.sort()
            found = dists[0][1]
            if verbose:
                print(f"  WARN label {lab} not inside any room; nearest dist {dists[0][0]:.3f}")
        used[found] = True
        u = lab.get("unit")
        rows.append((lab["type"], u, parts[found].area, found))
        if u is not None and lab["type"] != "balcony":
            units[u] = units.get(u, 0.0) + parts[found].area
    if verbose:
        for typ, u, a, i in rows:
            print(f"  {typ:10s} unit={u} area={a:7.3f}")
        for i, p in enumerate(parts):
            if not used[i]:
                c = p.representative_point()
                print(f"  UNUSED region area={p.area:7.3f} at ({c.x:.2f},{c.y:.2f})")
        print("  UNIT NET:", {k: round(v, 3) for k, v in sorted(units.items())})
    return units, parts, rows, used

if __name__ == "__main__":
    # validate on the worked example
    ex = {"facade": 0.2,
     "walls": [{"path": [[6, 0], [6, 9]], "thickness": 0.2},
               {"path": [[11.5, 0], [11.5, 9]], "thickness": 0.2},
               {"path": [[0, 4.5], [6, 4.5]], "thickness": 0.12},
               {"path": [[6, 5.5], [11.5, 5.5]], "thickness": 0.12},
               {"path": [[9, 5.5], [9, 9]], "thickness": 0.12},
               {"path": [[6, 3.5], [11.5, 3.5]], "thickness": 0}],
     "labels": [{"at": [3, 2.3], "type": "living", "unit": 0},
                {"at": [3, 6.7], "type": "bedroom", "unit": 0},
                {"at": [8.7, 1.8], "type": "kitchen", "unit": 0},
                {"at": [8.7, 4.5], "type": "corridor", "unit": 0},
                {"at": [7.5, 7.2], "type": "bathroom", "unit": 0},
                {"at": [10.2, 7.2], "type": "storeroom", "unit": 0},
                {"at": [12.7, 4.5], "type": "corridor"}],
     "doors": []}
    outline = [[0,0],[14,0],[14,9],[0,9]]
    print("EXAMPLE (expect ~92.9 total):")
    assign(outline, ex["facade"], ex["walls"], [], ex["labels"])
