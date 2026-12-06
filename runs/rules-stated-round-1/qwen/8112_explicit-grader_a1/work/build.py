import math, json
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union
from shapely import affinity

OUT = [[1.73, 10.64], [1.87, 10.82], [3.65, 13.21], [5.32, 12.21], [9.42, 17.69], [9.98, 18.45], [8.53, 19.79], [10.43, 22.32], [10.58, 22.52], [12.14, 24.6], [12.48, 25.07], [12.9, 24.82], [14.1, 24.1], [14.74, 24.95], [18.83, 30.42], [18.82, 30.42], [17.34, 31.69], [19.13, 34.08], [19.2, 34.18], [20.97, 36.54], [22.62, 35.55], [22.86, 35.87], [31.7, 29.26], [31.71, 29.27], [31.97, 29.08], [29.5, 25.78], [29.25, 25.97], [29.24, 25.97], [29.14, 26.05], [28.79, 26.32], [26.25, 22.92], [24.79, 20.97], [20.83, 15.68], [20.43, 15.13], [16.01, 9.21], [15.02, 7.89], [14.58, 7.3], [12.01, 3.87], [12.73, 3.34], [12.59, 3.16], [12.6, 3.14], [10.45, 0.26], [10.44, 0.26], [10.25, 0.0], [3.64, 4.95], [1.48, 6.56], [1.47, 6.55], [1.22, 6.73], [1.42, 7.0], [0.96, 7.43], [0.0, 8.32]]
THETA = math.atan2(5.47, 4.09)
C, S = math.cos(THETA), math.sin(THETA)
def fwd(p):  # rotated (a,b) -> world (x,y)
    return (p[0]*C - p[1]*S, p[0]*S + p[1]*C)
def inv(p):  # world -> rotated
    return (p[0]*C + p[1]*S, -p[0]*S + p[1]*C)

PLATE = Polygon(OUT)
PLATE_R = affinity.rotate(PLATE, -math.degrees(THETA), origin=(0,0))
CORES_R = [Polygon([inv(p) for p in [[11.09,11.76],[15.21,8.68],[13.87,6.89],[9.75,9.97]]]),
           Polygon([inv(p) for p in [[25.08,21.89],[20.93,24.99],[22.3,26.82],[26.45,23.71]]])]
FACADE = 0.2

# vertex cache for consistent rounding in world coords
_vc = {}
def W(p):
    key = (round(p[0],4), round(p[1],4))
    if key not in _vc:
        x,y = fwd(p)
        _vc[key] = [round(x,2), round(y,2)]
    return _vc[key]

walls = []   # (path_rot, thickness)
labels = []  # (at_rot, type, unit)
doors = []   # (at_rot, width, kind)
def wall(pts, t): walls.append((pts, t))
def label(p, ty, u=None): labels.append((p, ty, u))
def door(p, w, k): doors.append((p, w, k))

def clip_to_plate(pts):
    ls = LineString(pts)
    inter = ls.intersection(PLATE_R)
    return inter

def compute_spaces():
    inner = PLATE_R.buffer(-FACADE)
    bands = []
    for pts, t in walls:
        if t <= 0: continue
        ls = LineString(pts)
        bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
    wb = unary_union(bands) if bands else Polygon()
    free = inner.difference(wb)
    for cp in CORES_R:
        free = free.difference(cp)
    spaces = []
    geoms = free.geoms if hasattr(free,'geoms') else [free]
    for g in geoms:
        if g.area < 0.05: continue
        lab = None
        for p,ty,u in labels:
            if g.contains(Point(p)) or g.buffer(0.02).contains(Point(p)):
                lab = (ty,u); break
        spaces.append((g, lab))
    return spaces, inner, wb

def report():
    spaces, inner, wb = compute_spaces()
    units = {}
    pub = 0.0
    unused = 0.0
    print("=== spaces ===")
    for g,lab in spaces:
        if lab is None:
            unused += g.area
            print(f"  UNUSED area={g.area:.2f} centroid={g.centroid.x:.2f},{g.centroid.y:.2f}")
            continue
        ty,u = lab
        if u is None:
            pub += g.area
            print(f"  PUBLIC {ty} area={g.area:.2f}")
        else:
            units.setdefault(u, []).append((ty,g.area))
    print("=== units ===")
    for u in sorted(units):
        rooms = units[u]
        net = sum(a for ty,a in rooms if ty!='balcony')
        print(f" unit {u}: net={net:.2f}  " + " ".join(f"{ty}:{a:.1f}" for ty,a in rooms))
    print(f"public corridor={pub:.2f} ({100*pub/PLATE_R.area:.2f}%)  unused={unused:.2f} ({100*unused/PLATE_R.area:.2f}%)")
    # coverage
    covered = inner.area - unused  # inner includes walls? inner minus free... approximate
    print(f"plate={PLATE_R.area:.2f} inner={inner.area:.2f} wallband={wb.area:.2f}")
    return spaces

def emit(path):
    obj = {"facade": FACADE, "walls": [], "labels": [], "doors": []}
    for pts,t in walls:
        obj["walls"].append({"path":[W(p) for p in pts], "thickness": t})
    for p,ty,u in labels:
        d = {"at": W(p), "type": ty}
        if u is not None: d["unit"] = u
        obj["labels"].append(d)
    for p,w,k in doors:
        obj["doors"].append({"at": W(p), "width": w, "kind": k})
    with open(path,"w") as f:
        json.dump(obj, f)
    return obj
