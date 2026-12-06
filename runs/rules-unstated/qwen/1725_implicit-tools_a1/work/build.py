"""Build the floor layout in the building-aligned (u,v) frame, emit walls/labels/doors in xy."""
import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity
from data import OUTLINE, CORES, PROG
from frame import to_uv, to_xy, CA, SA, O

FACADE = 0.40
P_uv = Polygon(to_uv(OUTLINE))
CORES_uv = [Polygon(to_uv(c["polygon"])) for c in CORES]

# south / north facade inner-face approximations (piecewise, from outline analysis)
SOUTH = [(0, 3.82, 0.00), (3.82, 10.66, 1.14), (10.66, 17.90, -1.15), (17.90, 21.48, -2.64),
         (21.48, 25.69, -2.76), (25.69, 28.63, -3.87), (28.63, 32.54, -3.05), (32.54, 35.85, -4.90),
         (35.85, 40.09, -5.06), (40.09, 44.55, -6.18), (44.55, 47.98, -5.10), (47.98, 49.58, -0.18),
         (49.58, 51.15, 3.59)]
NORTH = [(-0.47, 4.16, 15.11), (4.16, 9.44, 14.12), (9.44, 15.91, 13.35), (15.92, 22.09, 11.97),
         (22.09, 25.94, 10.28), (25.94, 32.20, 7.82), (32.21, 39.79, 9.05), (39.79, 46.84, 10.03),
         (46.84, 51.15, 7.73)]

def vspan(u):
    """outline v-extent at given u (list of (lo,hi))"""
    ln = P_uv.intersection(LineString([(u, -40), (u, 40)]))
    out = []
    geoms = ln.geoms if hasattr(ln, "geoms") else [ln]
    for g in geoms:
        ys = [c[1] for c in g.coords]
        out.append((min(ys), max(ys)))
    return out

def uspan(v):
    ln = P_uv.intersection(LineString([(-40, v), (60, v)]))
    out = []
    geoms = ln.geoms if hasattr(ln, "geoms") else [ln]
    for g in geoms:
        xs = [c[0] for c in g.coords]
        out.append((min(xs), max(xs)))
    return out

WALLS = []   # (path_uv, thickness)
def W(pts, t):
    WALLS.append(([(float(a), float(b)) for a, b in pts], float(t)))

def VW(u, v0, v1, t):
    W([(u, v0), (u, v1)], t)

def HW(v, u0, u1, t):
    W([(u0, v), (u1, v)], t)

def fullVW(u, t):
    for lo, hi in vspan(u):
        VW(u, lo + 0.05, hi - 0.05, t)

def fullHW(v, t):
    for lo, hi in uspan(v):
        HW(v, lo + 0.05, hi - 0.05, t)

# ---------------------------------------------------------------- main structure
VW(4.50, 0.05, 10.78, 0.25)     # unit0 | unit1 / corridor A
fullVW(18.60, 0.30)    # unit1 | unit2   (shaft 1)
fullVW(28.10, 0.30)    # unit2 | unit4
fullVW(40.00, 0.30)    # unit4 | unit3 / landing C / stair11

# west core walls
VW(10.965, 8.02, 13.35, 0.29)   # corridor A / unit0 store | stair8 + lift9
VW(13.02, 9.90, 12.99, 0.22)   # lift9 | stair8
VW(15.63, 8.04, 13.35, 0.24)    # stair8 | landing B
HW(8.43, 4.50, 10.84, 0.20)     # corridor A south  (unit1)
HW(10.78, -0.50, 10.84, 0.20)   # corridor A north + unit0 hall|living
HW(8.235, 11.07, 15.53, 0.43)   # stair8 south (unit1), shaft6
HW(8.04, 15.63, 18.60, 0.20)    # landing B south (unit1)
HW(10.97, 11.09, 12.92, 0.28)   # lift9 south (stair8)

# east core walls
VW(32.39, 1.70, 8.65, 0.45)     # unit4 | lift4/stair11 west, shaft10
HW(5.725, 32.60, 34.40, 0.37)   # lift4 | stair11
HW(3.53, 32.605, 34.40, 0.22)   # lift4 south | unit4
VW(34.50, 3.63, 5.56, 0.24)     # lift4 east | landing C
HW(5.99, 34.30, 40.00, 0.44)    # stair11 south | landing C, shaft7
HW(8.66, 32.60, 40.00, 0.12)    # stair11 north | facade
HW(4.11, 34.60, 40.00, 0.22)    # landing C south | unit4, shaft3

# ---------------------------------------------------------------- unit 0  (2.5 rm, 64)
VW(5.89, 10.78, 14.12, 0.25)    # living | dining  (shaft12)
VW(9.29, 10.78, 13.35, 0.25)    # dining | store   (shaft0)
HW(5.20, 0.0, 4.50, 0.12)       # bedroom | kitchen/hall
VW(2.90, 5.20, 10.78, 0.12)     # kitchen/bath | hall
HW(8.05, 0.0, 2.90, 0.12)       # kitchen | bath

# ---------------------------------------------------------------- unit 1  (3.5 rm, 102)
HW(7.18, 4.50, 11.175, 0.12)    # bedrooms | hall
VW(7.60, 1.14, 7.18, 0.12)      # bedroom1 | bedroom2
VW(11.175, 1.14, 7.18, 0.25)    # bedroom2 | living (shaft5)
HW(4.60, 11.175, 16.60, 0.12)    # living | bath/store
HW(6.80, 11.175, 15.00, 0.12)    # bath/store | hall
VW(13.80, 4.60, 6.80, 0.12)     # bath | store
VW(15.00, 4.60, 6.80, 0.12)     # store | hall link
VW(16.60, -2.64, 2.50, 0.12)    # living | kitchen
VW(16.60, 2.50, 5.50, 0.0)      # living | dining (open)
VW(16.60, 5.50, 8.04, 0.12)     # hall | store3
HW(2.50, 16.60, 18.60, 0.12)    # kitchen | dining
HW(5.50, 16.60, 18.60, 0.12)    # dining | store3

# ---------------------------------------------------------------- unit 2  (4.5 rm, 111)
HW(5.00, 18.60, 28.10, 0.12)    # living/bath/store | hall
HW(3.70, 18.60, 28.10, 0.12)    # hall | south rooms
VW(23.50, 5.00, 11.97, 0.12)    # living | bath
VW(25.40, 5.00, 10.28, 0.12)    # bath | store
VW(21.50, -3.87, 3.70, 0.12)    # bed1 | bed2
VW(24.00, -3.87, 3.70, 0.12)    # bed2 | kitchen
VW(26.00, -3.87, 3.70, 0.12)    # kitchen | bed3

# ---------------------------------------------------------------- unit 4  (3.5 rm, 99)
HW(1.70, 28.10, 40.00, 0.12)    # south rooms | north
HW(4.00, 28.10, 32.39, 0.12)    # bath/hallW | bed2
VW(30.50, 1.70, 4.00, 0.12)     # bath | hallW
VW(34.00, -4.90, 1.70, 0.12)    # living | kitchen
VW(36.40, -5.06, 1.70, 0.12)    # kitchen | bed1
HW(2.60, 32.605, 40.00, 0.12)   # hallE | store

# ---------------------------------------------------------------- unit 3  (4.5 rm, 117)
HW(1.00, 40.00, 49.50, 0.12)    # south rooms | middle
HW(2.50, 42.00, 49.50, 0.12)    # middle lower | hall corridor
HW(4.00, 40.00, 51.10, 0.12)    # hall corridor | north rooms
VW(42.00, 1.00, 2.50, 0.12)     # hall | bath1
VW(44.50, 1.00, 2.50, 0.12)     # bath1 | bath2
VW(47.00, 1.00, 2.50, 0.12)     # bath2 | store
VW(45.00, -6.18, 1.00, 0.0)     # living | kitchen (open plan)
VW(43.50, 4.00, 10.03, 0.12)    # bed1 | bed2
VW(42.00, 4.00, 5.79, 0.12)     # vestibule | bed1
HW(5.79, 40.00, 42.00, 0.12)    # vestibule north
VW(47.00, 3.59, 7.73, 0.12)     # bed2 | bed3
# shaft2 duct chase inside bed2
W([(44.80, 6.68), (45.01, 6.68), (45.01, 8.87), (44.80, 8.87), (44.80, 6.68)], 0.12)

# ---------------------------------------------------------------- labels (uv)
LABELS = [
    # unit 0
    (2.1, 2.8, "bedroom", 0), (1.8, 6.6, "kitchen", 0), (2.2, 10.2, "bathroom", 0),
    (3.6, 7.9, "corridor", 0), (2.0, 12.6, "living", 0), (7.5, 12.3, "dining", 0),
    (10.1, 11.9, "storeroom", 0),
    # unit 1
    (5.9, 3.8, "bedroom", 1), (9.3, 3.8, "bedroom", 1), (7.5, 7.7, "corridor", 1),
    (13.5, 1.8, "living", 1), (17.6, 0.2, "kitchen", 1), (17.6, 3.9, "dining", 1),
    (12.3, 5.7, "bathroom", 1), (14.4, 5.7, "storeroom", 1), (17.6, 6.7, "storeroom", 1),
    # unit 2
    (21.0, 8.5, "living", 2), (25.0, 0.0, "kitchen", 2), (27.0, 0.0, "bedroom", 2),
    (20.0, 0.5, "bedroom", 2), (22.8, 0.5, "bedroom", 2), (26.7, 6.2, "storeroom", 2),
    (24.4, 7.5, "bathroom", 2), (22.0, 4.3, "corridor", 2),
    # unit 4
    (31.0, -0.5, "living", 4), (35.2, -2.0, "kitchen", 4), (38.2, -1.5, "bedroom", 4),
    (30.3, 5.7, "bedroom", 4), (29.5, 2.9, "bathroom", 4), (31.3, 2.9, "corridor", 4),
    (37.5, 3.4, "corridor", 4), (38.0, 2.1, "storeroom", 4),
    # unit 3
    (42.5, -2.5, "living", 3), (46.3, -2.5, "kitchen", 3), (41.0, 3.2, "corridor", 3), (41.0, 5.0, "corridor", 3),
    (43.2, 1.8, "bathroom", 3), (45.7, 1.8, "bathroom", 3), (48.2, 1.8, "storeroom", 3),
    (41.8, 7.0, "bedroom", 3), (45.2, 7.0, "bedroom", 3), (49.0, 5.5, "bedroom", 3),
    # public
    (7.5, 9.6, "corridor", None), (17.0, 10.0, "corridor", None), (37.3, 5.0, "corridor", None),
]

DOORS = [
    # entrances
    (4.50, 9.6, 0.95, "entrance"),    # unit0 from corridor A
    (9.80, 8.43, 0.95, "entrance"),   # unit1 from corridor A
    (18.60, 9.8, 0.95, "entrance"),   # unit2 from landing B
    (37.00, 4.11, 0.95, "entrance"),  # unit4 from landing C
    (40.00, 4.6, 0.90, "entrance"),   # unit3 from landing C
    # core doors
    (10.965, 9.5, 1.00, "room"),      # corridor A -> stair8
    (15.63, 9.8, 1.00, "room"),       # landing B -> stair8
    (12.00, 10.97, 0.90, "room"),     # lift9 -> stair8
    (37.00, 5.99, 1.00, "room"),      # landing C -> stair11
    (34.50, 4.9, 0.90, "room"),       # lift4 -> landing C
    # unit 0
    (3.60, 5.20, 0.85, "room"), (2.90, 6.60, 0.85, "room"), (2.90, 9.30, 0.80, "room"),
    (3.60, 10.78, 0.85, "room"), (5.89, 12.20, 0.85, "room"), (9.29, 11.90, 0.80, "room"),
    # unit 1
    (5.90, 7.18, 0.85, "room"), (9.30, 7.18, 0.85, "room"), (15.80, 4.60, 0.85, "room"),
    (12.30, 6.80, 0.80, "room"), (14.40, 6.80, 0.80, "room"), (16.60, 1.00, 0.85, "room"),
    (16.60, 6.80, 0.80, "room"),
    # unit 2
    (21.00, 5.00, 0.85, "room"), (23.50, 7.50, 0.80, "room"), (20.00, 3.70, 0.85, "room"),
    (22.80, 3.70, 0.85, "room"), (25.00, 3.70, 0.85, "room"), (27.00, 3.70, 0.85, "room"),
    (26.50, 5.00, 0.80, "room"),
    # unit 4
    (31.30, 1.70, 0.85, "room"), (31.30, 4.00, 0.85, "room"), (30.50, 2.90, 0.80, "room"),
    (35.20, 1.70, 0.85, "room"), (38.20, 1.70, 0.85, "room"), (38.00, 2.60, 0.80, "room"),
    (34.00, -0.50, 0.85, "room"),
    # unit 3
    (41.00, 1.00, 0.85, "room"), (43.20, 2.50, 0.80, "room"), (45.70, 2.50, 0.80, "room"),
    (48.20, 2.50, 0.80, "room"), (41.00, 4.00, 0.85, "room"), (42.00, 5.00, 0.85, "room"), (45.20, 4.00, 0.85, "room"),
    (48.50, 4.00, 0.85, "room"),
]

# ---------------------------------------------------------------- emit
def r2(x):
    return round(float(x), 2)

def uv2xy_path(pts):
    return [[r2(a), r2(b)] for a, b in to_xy(pts)]

def build():
    walls = [{"path": uv2xy_path(p), "thickness": t} for p, t in WALLS]
    labels = []
    for u, v, typ, unit in LABELS:
        xy = to_xy([(u, v)])[0]
        d = {"at": [r2(xy[0]), r2(xy[1])], "type": typ}
        if unit is not None:
            d["unit"] = unit
        labels.append(d)
    doors = []
    for u, v, w, kind in DOORS:
        xy = to_xy([(u, v)])[0]
        doors.append({"at": [r2(xy[0]), r2(xy[1])], "width": w, "kind": kind})
    return {"facade": FACADE, "walls": walls, "labels": labels, "doors": doors}

# ---------------------------------------------------------------- verification
def wall_band_uv():
    bands = []
    for p, t in WALLS:
        ls = LineString(p)
        if t <= 0:
            bands.append(ls.buffer(1e-7, cap_style=2, join_style=2))
        else:
            bands.append(ls.buffer(t / 2.0, cap_style=2, join_style=2))
    return unary_union(bands)

def verify(verbose=True):
    facade_band = P_uv.difference(P_uv.buffer(-FACADE))
    wb = wall_band_uv()
    cores = unary_union(CORES_uv)
    free = P_uv.difference(facade_band).difference(wb).difference(cores)
    polys = list(free.geoms) if hasattr(free, "geoms") else [free]
    polys = [p for p in polys if p.area > 1e-6]
    # assign labels
    assigned = {}
    unit_areas = {i: 0.0 for i in range(5)}
    public = 0.0
    unlabeled = []
    for p in polys:
        hit = None
        for u, v, typ, unit in LABELS:
            if p.contains(Point(u, v)):
                hit = (typ, unit)
                break
        if hit is None:
            unlabeled.append(p)
        else:
            if hit[1] is None:
                public += p.area
            else:
                unit_areas[hit[1]] += p.area
    covered = P_uv.area - sum(p.area for p in unlabeled)
    if verbose:
        print(f"plate {P_uv.area:.2f}  facade {facade_band.area:.2f}  walls {wb.intersection(P_uv).area:.2f}  cores {cores.area:.2f}")
        print(f"public {public:.2f}  unlabeled {sum(p.area for p in unlabeled):.2f}  coverage {covered/P_uv.area*100:.2f}%")
        for i in range(5):
            tgt = PROG[i]["net_area"]
            print(f"unit {i}: {unit_areas[i]:7.2f}  target {tgt}  dev {(unit_areas[i]-tgt)/tgt*100:+6.1f}%")
        print("unlabeled regions:")
        for p in sorted(unlabeled, key=lambda q: -q.area):
            c = p.centroid
            print(f"   area {p.area:6.2f}  centroid uv ({c.x:6.2f},{c.y:6.2f})  bounds {tuple(round(x,2) for x in p.bounds)}")
        print("rooms:")
        for p in polys:
            hits = [(u, v, typ, unit) for u, v, typ, unit in LABELS if p.contains(Point(u, v))]
            if len(hits) != 1:
                print(f"   !! region area {p.area:.2f} has {len(hits)} labels: {hits}")
            for u, v, typ, unit in hits:
                print(f"   u{unit} {typ:10s} {p.area:6.2f}  at ({u},{v})")
        for u, v, typ, unit in LABELS:
            if not any(p.contains(Point(u, v)) for p in polys):
                print(f"   !! label ({u},{v}) {typ} u{unit} hits no region")
    return unit_areas, public, unlabeled, polys

def plot(fname="layout.png"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MPoly
    facade_band = P_uv.difference(P_uv.buffer(-FACADE))
    wb = wall_band_uv()
    cores = unary_union(CORES_uv)
    free = P_uv.difference(facade_band).difference(wb).difference(cores)
    polys = [p for p in (free.geoms if hasattr(free, "geoms") else [free]) if p.area > 1e-6]
    fig, ax = plt.subplots(figsize=(26, 11))
    xs, ys = P_uv.exterior.xy
    ax.plot(xs, ys, "-", color="k", lw=1.2)
    cmap = {0: "#f4a582", 1: "#92c5de", 2: "#a6dba0", 3: "#d7b5d8", 4: "#fddbc7", None: "#ffffbf"}
    for p in polys:
        hit = None
        for u, v, typ, unit in LABELS:
            if p.contains(Point(u, v)):
                hit = (typ, unit)
                break
        col = cmap[hit[1]] if hit else "#cccccc"
        x, y = p.exterior.xy
        ax.fill(x, y, color=col, alpha=0.85, ec="none")
        c = p.centroid
        if hit:
            ax.text(c.x, c.y, f"{hit[0][:4]}\n{p.area:.1f}", fontsize=6, ha="center", va="center")
        else:
            ax.text(c.x, c.y, f"??\n{p.area:.1f}", fontsize=6, ha="center", color="red")
    for p, t in WALLS:
        if t > 0:
            b = LineString(p).buffer(t / 2, cap_style=2, join_style=2)
            x, y = b.exterior.xy
            ax.fill(x, y, color="#333333")
    for c in CORES_uv:
        x, y = c.exterior.xy
        ax.fill(x, y, color="#888888")
    for u, v, w, kind in DOORS:
        ax.plot([u], [v], "o", color="red" if kind == "entrance" else "blue", ms=3)
    ax.set_xticks(np.arange(0, 54, 1))
    ax.set_yticks(np.arange(-8, 17, 1))
    ax.grid(True, lw=0.25, alpha=0.5)
    ax.set_aspect("equal")
    fig.savefig(fname, dpi=110, bbox_inches="tight")
    plt.close(fig)


def check_doors():
    """each door must sit in a wall and connect two labelled spaces; check reachability"""
    facade_band = P_uv.difference(P_uv.buffer(-FACADE))
    wb = wall_band_uv()
    cores = unary_union(CORES_uv)
    free = P_uv.difference(facade_band).difference(wb).difference(cores)
    polys = [p for p in (free.geoms if hasattr(free, "geoms") else [free]) if p.area > 1e-6]
    lab = {}
    for i, p in enumerate(polys):
        for u, v, typ, unit in LABELS:
            if p.contains(Point(u, v)):
                lab[i] = (typ, unit)
                break
    def region_at(pt):
        for i, p in enumerate(polys):
            if p.buffer(0.02).contains(Point(pt)):
                return i
        return None
    problems = []
    edges = []
    for u, v, w, kind in DOORS:
        pt = Point(u, v)
        inwall = any(LineString(p).distance(pt) <= t / 2 + 0.02 for p, t in WALLS if t > 0)
        if not inwall:
            problems.append(f"door ({u},{v}) not in a wall")
            continue
        # find wall direction
        best = None
        for p, t in WALLS:
            if t <= 0:
                continue
            ls = LineString(p)
            if ls.distance(pt) <= t / 2 + 0.02:
                best = (p, t)
                break
        p, t = best
        # tangent from nearest segment
        dmin, tan = 1e9, (1, 0)
        for a, b in zip(p[:-1], p[1:]):
            seg = LineString([a, b])
            d = seg.distance(pt)
            if d < dmin:
                dmin = d
                tan = (b[0] - a[0], b[1] - a[1])
        n = np.hypot(*tan)
        nx, ny = -tan[1] / n, tan[0] / n
        off = t / 2 + 0.06
        r1 = region_at((u + nx * off, v + ny * off))
        r2 = region_at((u - nx * off, v - ny * off))
        if r1 is None or r2 is None or r1 == r2:
            problems.append(f"door ({u},{v}) connects {r1} / {r2}")
        else:
            edges.append((r1, r2, kind))
    # open-plan (zero thickness) separators connect freely
    for p, t in WALLS:
        if t > 0:
            continue
        for a, b in zip(p[:-1], p[1:]):
            tan = (b[0] - a[0], b[1] - a[1])
            n = np.hypot(*tan)
            nx, ny = -tan[1] / n, tan[0] / n
            for s in np.linspace(0.15, 0.85, 5):
                mx, my = a[0] + tan[0] * s, a[1] + tan[1] * s
                r1 = region_at((mx + nx * 0.05, my + ny * 0.05))
                r2 = region_at((mx - nx * 0.05, my - ny * 0.05))
                if r1 is not None and r2 is not None and r1 != r2:
                    edges.append((r1, r2, "open"))
    # reachability from public corridor
    adj = {}
    for a, b, k in edges:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    starts = [i for i, l in lab.items() if l[1] is None]
    seen = set(starts)
    stack = list(starts)
    while stack:
        x = stack.pop()
        for y in adj.get(x, ()):
            if y not in seen:
                seen.add(y)
                stack.append(y)
    for i, l in lab.items():
        if i not in seen:
            problems.append(f"unreachable space {l} area {polys[i].area:.2f} at {polys[i].centroid}")
    print("door problems:", len(problems))
    for pr in problems:
        print("  ", pr)
    return problems


if __name__ == "__main__":
    verify()
    check_doors()
    plot()
