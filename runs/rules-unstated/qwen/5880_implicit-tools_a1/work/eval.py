import json, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

OUTLINE = [[3.42,11.07],[3.43,10.37],[3.85,10.37],[3.85,10.36],[6.09,10.38],[7.25,10.39],[7.25,10.41],[7.61,10.41],[7.61,11.08],[8.87,11.09],[10.59,11.1],[10.59,10.46],[10.96,10.46],[10.96,10.45],[12.19,10.46],[14.35,10.48],[14.7,10.49],[14.7,11.11],[17.7,11.14],[17.71,10.47],[18.19,10.47],[18.2,9.46],[18.18,9.46],[18.21,6.55],[18.25,0.49],[18.26,0.49],[18.26,0.13],[9.65,0.07],[7.04,0.05],[3.13,0.02],[0.07,0.0],[0.07,0.61],[0.0,9.84],[0.05,9.84],[0.05,10.34],[0.41,10.35],[0.41,11.05]]
CORE = [[10.34,0.44],[7.94,0.42],[7.91,4.25],[10.31,4.27]]
outline = Polygon(OUTLINE)
core = Polygon(CORE)

def wall_band(path, t):
    if t <= 0:
        return None
    ls = LineString(path)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def evaluate(layout, verbose=True):
    fac = layout["facade"]
    interior = outline.buffer(-fac, join_style=2)
    bands = []
    zero_lines = []
    for w in layout["walls"]:
        if w["thickness"] > 0:
            bands.append(wall_band(w["path"], w["thickness"]))
        else:
            zero_lines.append(LineString(w["path"]))
    wall_union = unary_union(bands) if bands else Polygon()
    free = interior.difference(core).difference(wall_union)
    parts = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    # split by zero-thickness lines (keep pieces separate; do not re-union)
    for zl in zero_lines:
        nxt = []
        for g in parts:
            try:
                s = split(g, zl)
                nxt.extend(s.geoms)
            except Exception:
                nxt.append(g)
        parts = nxt
    polys = [g for g in parts if g.area > 0.05]
    # assign labels
    rooms = []
    for lab in layout["labels"]:
        p = Point(lab["at"])
        found = None
        for g in polys:
            if g.contains(p):
                found = g; break
        rooms.append((lab, found.area if found else None, found))
    unit_net = {}
    for lab, a, g in rooms:
        if a is None: continue
        if "unit" in lab:
            unit_net[lab["unit"]] = unit_net.get(lab["unit"],0)+a
    # coverage
    covered = unary_union([wall_union, core, outline.difference(interior)] + [g for _,_,g in rooms if g is not None])
    cov = covered.intersection(outline).area / outline.area
    dead = interior.difference(core).difference(wall_union)
    dead = dead.difference(unary_union([g for _,_,g in rooms if g is not None]))
    if verbose:
        print("interior area", round(interior.area,2), "core", round(core.area,2))
        for lab,a,g in rooms:
            print(lab.get("unit","pub"), lab["type"], round(a,2) if a else "UNLABELED/None", lab["at"])
        print("unit nets", {k:round(v,2) for k,v in unit_net.items()})
        print("coverage", round(cov*100,2), "%")
        print("dead area", round(dead.area,2))
        for g in (dead.geoms if dead.geom_type in ('MultiPolygon','GeometryCollection') else [dead]):
            if hasattr(g,'area') and g.area>0.1:
                print("  dead piece", round(g.area,2), g.bounds)
    return unit_net, cov, rooms

if __name__ == "__main__":
    layout = json.load(open(sys.argv[1]))
    evaluate(layout)
