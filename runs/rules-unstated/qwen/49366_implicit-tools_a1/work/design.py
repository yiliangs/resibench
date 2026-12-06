import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

INPUT = {"floor_id": 49366, "units": 2, "outline": [[3.73, 15.89], [4.1, 16.14], [0.0, 22.14], [9.68, 28.76], [14.51, 21.7], [13.61, 21.08], [16.74, 16.5], [18.52, 17.71], [18.5, 17.73], [18.79, 17.93], [19.87, 16.35], [21.46, 14.03], [21.48, 14.05], [21.61, 13.86], [21.69, 13.75], [21.23, 13.44], [25.59, 7.07], [15.26, 0.0], [9.44, 8.5], [9.02, 8.21], [6.89, 11.32], [3.95, 15.62], [3.93, 15.6]], "plate_area": 326.19,
 "cores": [{"type": "staircase", "polygon": {"exterior": [[16.82, 16.11], [18.72, 17.41], [21.17, 13.83], [20.05, 13.07], [17.02, 11.0], [14.58, 14.58], [16.81, 16.11]], "holes": [[[18.28, 15.61], [16.8, 14.6], [16.79, 14.62], [16.68, 14.54], [17.74, 12.98], [17.85, 13.06], [17.85, 13.07], [19.33, 14.08], [19.33, 14.07], [19.45, 14.15], [18.4, 15.7], [18.28, 15.62]]]}},
           {"type": "elevator", "polygon": [[19.25, 14.19], [17.77, 13.18], [16.87, 14.49], [18.35, 15.51]]}],
 "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 93}, {"unit_index": 1, "rooms": 2.5, "net_area": 87}]}

outline = Polygon(INPUT["outline"])
A = np.array([0.0, 22.14])
D = np.array([15.26, 0.0]); B = np.array([9.68, 28.76])
v = (D - A) / np.linalg.norm(D - A)   # long axis
u = (B - A) / np.linalg.norm(B - A)   # short axis

def st2xy(p):
    s, t = p
    q = A + s * v + t * u
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

def xy2st(p):
    d = np.array(p) - A
    return (float(d @ v), float(d @ t)) if False else (float(d @ v), float(d @ u))

def core_poly(c):
    pg = c["polygon"]
    if isinstance(pg, dict):
        return Polygon(pg["exterior"], pg.get("holes", []))
    return Polygon(pg)

cores = [core_poly(c) for c in INPUT["cores"]]

# ---------------- design in (s,t) frame ----------------
FACADE = 0.3
# walls: (path in st, thickness)
walls_st = [
    # demising unit0 / public corridor
    ([(9.7, 5.5), (9.7, 10.63)], 0.25),
    ([(9.7, 5.5), (13.0, 5.5)], 0.25),
    # demising unit0 / unit1
    ([(13.0, -0.5), (13.0, 5.5)], 0.30),
    # demising corridor / unit1 (south of corridor)
    ([(13.0, 5.5), (18.86, 5.5)], 0.25),
    # stair walls (offset outward so as not to intrude into core)
    ([(14.32, 7.55), (18.86, 7.55)], 0.25),     # SW face, corridor side
    ([(14.32, 7.55), (14.32, 12.78)], 0.25),    # NW face
    ([(18.86, 5.5), (18.86, 7.55), (19.03, 7.55), (19.03, 12.78)], 0.25),  # corridor end + SE face
    # ---- unit 0 internal ----
    ([(4.8, 0.0), (4.8, 11.88)], 0.12),         # living | bedA/hall/kitchen
    ([(4.8, 5.5), (9.7, 5.5)], 0.12),           # bedA/bedB | hall
    ([(4.8, 7.4), (7.6, 7.4)], 0.12),           # hall | kitchen
    ([(7.6, 7.4), (7.6, 12.0)], 0.12),          # kitchen | hall
    ([(8.2, -0.5), (8.2, 5.5)], 0.12),          # bedA | bedB
    ([(11.6, -0.5), (11.6, 5.5)], 0.12),        # bedB | bath
    ([(2.8, 4.0), (2.8, 11.75)], 0.15),         # loggia | living
    ([(0.0, 4.0), (2.8, 4.0)], 0.15),           # loggia | living
    # ---- unit 1 internal ----
    ([(16.4, -0.5), (16.4, 5.5)], 0.12),        # bedroom | bath/hall
    ([(16.4, 4.2), (20.6, 4.2)], 0.12),         # bath/storage | hall
    ([(17.86, 0.0), (17.86, 4.2)], 0.12),       # bath | storage
    ([(20.6, 0.0), (20.6, 6.8)], 0.12),         # storage/hall | living
    ([(18.86, 6.8), (20.6, 6.8)], 0.12),        # hall | living (north arm)
    ([(20.6, 6.8), (22.6, 6.8)], 0.12),         # living | kitchen
    ([(20.6, 6.8), (20.6, 12.40)], 0.12),       # living | kitchen (west)
    ([(22.6, 6.8), (22.6, 12.47)], 0.12),       # kitchen | living (east)
    ([(24.2, 0.0), (24.2, 12.52)], 0.15),       # living | loggia1
]

labels_st = [
    ((3.6, 8.6), "living", 0),
    ((6.2, 9.6), "kitchen", 0),
    ((6.5, 2.7), "bedroom", 0),
    ((9.9, 2.7), "bedroom", 0),
    ((12.3, 2.7), "bathroom", 0),
    ((8.7, 6.4), "corridor", 0),
    ((1.2, 8.5), "balcony", 0),
    ((12.0, 8.3), "corridor", None),
    ((14.7, 2.7), "bedroom", 1),
    ((17.1, 2.0), "storeroom", 1),
    ((19.2, 2.0), "storeroom", 1),
    ((19.7, 5.4), "corridor", 1),
    ((19.8, 9.6), "bathroom", 1),
    ((21.6, 9.6), "kitchen", 1),
    ((22.5, 3.4), "living", 1),
    ((25.5, 6.0), "balcony", 1),
]

doors_st = [
    ((15.1, 7.55), 1.0, "room"),        # corridor -> staircase
    ((9.7, 8.8), 1.0, "entrance"),      # corridor -> unit0 hall
    ((18.86, 6.0), 1.0, "entrance"),    # corridor -> unit1 hall
    # unit0
    ((4.8, 6.7), 0.9, "room"),          # hall -> living
    ((6.2, 7.4), 0.9, "room"),          # hall -> kitchen
    ((6.5, 5.5), 0.9, "room"),          # hall -> bedA
    ((9.0, 5.5), 0.9, "room"),          # hall -> bedB
    ((11.6, 4.0), 0.8, "room"),         # bedB -> bath (ensuite)
    ((2.8, 8.5), 0.9, "room"),          # living -> loggia
    # unit1
    ((16.4, 4.8), 0.9, "room"),         # hall -> bedroom
    ((17.1, 4.2), 0.8, "room"),         # hall -> storage small
    ((19.2, 4.2), 0.8, "room"),         # hall -> storage
    ((19.7, 6.8), 0.8, "room"),         # hall -> bathroom
    ((20.6, 5.5), 0.9, "room"),         # hall -> living
    ((21.6, 6.8), 0.9, "room"),         # living -> kitchen
    ((24.2, 3.4), 0.9, "room"),         # living -> loggia
]

def build():
    walls = [{"path": [st2xy(p) for p in path], "thickness": th} for path, th in walls_st]
    labels = [{"at": st2xy(p), "type": ty, **({} if un is None else {"unit": un})} for p, ty, un in labels_st]
    doors = [{"at": st2xy(p), "width": w, "kind": k} for p, w, k in doors_st]
    return {"facade": FACADE, "walls": walls, "labels": labels, "doors": doors}

# ---------------- simulation of converter ----------------
def simulate(layout, verbose=True):
    facade = layout["facade"]
    inner = outline.buffer(-facade, join_style=2)
    facade_band = outline.difference(inner)
    wall_polys = []
    for w in layout["walls"]:
        ls = LineString(w["path"])
        if w["thickness"] > 0:
            wall_polys.append(ls.buffer(w["thickness"] / 2, cap_style=2, join_style=2))
    solid = unary_union([facade_band] + wall_polys + cores)
    free = outline.difference(solid)
    polys = list(free.geoms) if isinstance(free, (MultiPolygon,)) else [free]
    polys = [p for p in polys if p.area > 1e-6]
    # assign labels
    results = []
    used = set()
    for lab in layout["labels"]:
        pt = Point(lab["at"])
        hit = None
        for i, p in enumerate(polys):
            if p.contains(pt):
                hit = i; break
        if hit is None:
            results.append((lab, None, 0.0))
        else:
            results.append((lab, hit, polys[hit].area))
            used.add(hit)
    unlabeled = [(i, p.area) for i, p in enumerate(polys) if i not in used and p.area > 0.05]
    net = {}
    for lab, i, a in results:
        if lab["type"] == "balcony" or i is None:
            continue
        un = lab.get("unit")
        net[un] = net.get(un, 0.0) + a
    covered = unary_union([p for i, p in enumerate(polys) if i in used] + [solid]).intersection(outline).area
    if verbose:
        print("plate", round(outline.area, 2))
        for lab, i, a in results:
            print(f"  {str(lab.get('unit')):>4} {lab['type']:<9} area={a:7.2f}  {'OK' if i is not None else 'LABEL NOT IN ANY SPACE'}")
        print("net per unit:", {k: round(vv, 2) for k, vv in net.items()})
        print("unlabeled spaces:", [(i, round(a, 2), [round(c, 2) for c in polys[i].centroid.coords[0]], [round(c, 2) for c in xy2st(polys[i].centroid.coords[0])]) for i, a in unlabeled])
        print("coverage %:", round(100 * covered / outline.area, 2))
    return results, polys, net, covered / outline.area

if __name__ == "__main__":
    layout = build()
    simulate(layout)
    with open("/home/agent/work/layout.json", "w") as f:
        json.dump(layout, f)
    # plot
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(12, 12))
    ax.plot(*outline.exterior.xy, "k-", lw=2)
    for c in cores:
        ax.plot(*c.exterior.xy, "r-", lw=1.5)
        for h in c.interiors:
            ax.plot(*h.xy, "r--", lw=1)
    for w in layout["walls"]:
        ls = LineString(w["path"])
        if w["thickness"] > 0:
            b = ls.buffer(w["thickness"] / 2, cap_style=2)
            ax.fill(*b.exterior.xy, color="0.3")
        else:
            ax.plot(*ls.xy, "g-", lw=0.8)
    for lab in layout["labels"]:
        ax.plot(*lab["at"], "b.")
        ax.annotate(lab["type"] + ("" if lab.get("unit") is None else str(lab["unit"])), lab["at"], fontsize=7)
    for d in layout["doors"]:
        ax.plot(*d["at"], "mo", ms=4)
    ax.set_aspect("equal")
    fig.savefig("/home/agent/work/plan.png", dpi=110)
    print("saved")
