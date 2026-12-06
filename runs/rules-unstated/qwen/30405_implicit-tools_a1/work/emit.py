import json, math
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import design as d
from geom import to_global, outline, cores

def r2(p):
    return [round(p[0],2), round(p[1],2)]

def extend(path, e=0.05):
    p = list(path)
    if len(p) < 2:
        return p
    # extend first point backwards along first segment
    ax,ay = p[0]; bx,by = p[1]
    L = math.hypot(bx-ax, by-ay)
    if L>0:
        p[0] = (ax-(bx-ax)/L*e, ay-(by-ay)/L*e)
    cx,cy = p[-2]; dx,dy = p[-1]
    L = math.hypot(dx-cx, dy-cy)
    if L>0:
        p[-1] = (dx+(dx-cx)/L*e, dy+(dy-cy)/L*e)
    return p

walls_out = []
for path, th in d.W:
    gp = [r2(to_global(q)) for q in extend(path)]
    walls_out.append({"path": gp, "thickness": th})

labels_out = []
for seed, typ, unit in d.L:
    g = r2(to_global(seed))
    lab = {"at": g, "type": typ}
    if unit is not None:
        lab["unit"] = unit
    labels_out.append(lab)

doors_out = []
for pt, w, kind in d.D:
    doors_out.append({"at": r2(to_global(pt)), "width": w, "kind": kind})

out = {"facade": d.FACADE, "walls": walls_out, "labels": labels_out, "doors": doors_out}

# ---- validation in local frame ----
interior = d.interior
bufs = [LineString(p).buffer(th/2, cap_style=2, join_style=2) for p,th in d.W if th>0]
solid = unary_union(bufs + cores)
# labels clear of walls
for seed,typ,unit in d.L:
    pt = Point(seed)
    assert interior.contains(pt), f"label {typ}{unit} outside interior {seed}"
    for p,th in d.W:
        if th>0 and LineString(p).distance(pt) <= th/2 + 0.01:
            raise AssertionError(f"label {typ}{unit} in wall {seed}")
# doors on a wall centreline
for pt,w,kind in d.D:
    P = Point(pt)
    ok = any(th>0 and LineString(p).distance(P) <= th/2 + 0.02 for p,th in d.W)
    assert ok, f"door not on wall {pt} {kind}"
# coverage
facade_band = outline.difference(interior)
cov = unary_union([interior]+bufs+cores+[facade_band])
print("coverage %.2f%%" % (100*cov.intersection(outline).area/outline.area))
print("walls", len(walls_out), "labels", len(labels_out), "doors", len(doors_out))

with open("/home/agent/work/layout.json","w") as f:
    json.dump(out, f)
print("written layout.json")
