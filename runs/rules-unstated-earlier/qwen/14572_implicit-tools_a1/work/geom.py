import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import buffer

DATA = {"floor_id": 14572, "units": 5, "outline": [[1.39, 2.01], [1.22, 2.0], [0.0, 19.16], [0.31, 19.19], [5.82, 19.58], [6.04, 19.59], [5.97, 20.66], [5.95, 20.98], [5.78, 20.97], [5.73, 21.58], [6.05, 21.6], [6.06, 21.43], [9.22, 21.66], [12.0, 21.86], [12.0, 21.88], [12.21, 21.9], [12.21, 21.87], [15.3, 22.09], [18.14, 22.29], [18.13, 22.46], [18.46, 22.48], [18.5, 21.88], [18.33, 21.87], [18.41, 20.75], [18.43, 20.48], [20.14, 20.6], [23.87, 20.86], [24.12, 20.88], [24.43, 20.9], [24.55, 19.2], [24.64, 17.94], [24.66, 17.69], [25.64, 3.92], [25.65, 3.73], [25.48, 3.71], [25.58, 2.34], [25.75, 2.35], [25.79, 1.73], [25.47, 1.71], [25.46, 1.87], [20.04, 1.49], [20.03, 1.49], [20.04, 1.42], [19.83, 1.41], [19.82, 1.47], [13.69, 1.04], [9.32, 0.72], [9.32, 0.63], [9.1, 0.62], [9.1, 0.71], [5.14, 0.43], [1.67, 0.18], [1.68, 0.02], [1.36, 0.0], [1.32, 0.63], [1.49, 0.64], [1.43, 1.38]], "plate_area": 489.41,
 "cores": [{"type": "elevator", "polygon": [[11.12, 11.55], [11.01, 13.18], [12.58, 13.3], [12.7, 11.66]]},
           {"type": "staircase", "polygon": [[12.82, 11.41], [12.99, 11.42], [12.77, 14.52], [15.3, 14.7], [15.52, 11.58], [15.79, 11.6], [15.79, 11.63], [16.94, 11.71], [17.04, 10.28], [15.41, 10.17], [15.4, 10.17], [8.67, 9.69], [8.57, 11.1], [12.81, 11.41]]}],
 "programme": [{"unit_index": 0, "rooms": 2.5, "net_area": 45}, {"unit_index": 1, "rooms": 2.5, "net_area": 45}, {"unit_index": 2, "rooms": 3.5, "net_area": 78}, {"unit_index": 3, "rooms": 3.5, "net_area": 72}, {"unit_index": 4, "rooms": 4.5, "net_area": 100}]}

OUTLINE = Polygon(DATA["outline"])
CORES = [Polygon(c["polygon"]) if isinstance(c["polygon"], list) else Polygon(c["polygon"]["exterior"], c["polygon"]["holes"]) for c in DATA["cores"]]


def wall_band(w):
    ls = LineString(w["path"])
    t = w["thickness"]
    if t <= 0:
        return ls.buffer(0.001, cap_style=3)
    return ls.buffer(t / 2.0, cap_style=2, join_style=2)


def faces(layout):
    f = layout["facade"]
    inner = OUTLINE.buffer(-f, join_style=2)
    bands = [wall_band(w) for w in layout["walls"]]
    solid = unary_union(bands + CORES)
    free = inner.difference(solid)
    polys = []
    geoms = free.geoms if hasattr(free, "geoms") else [free]
    for g in geoms:
        if isinstance(g, Polygon) and g.area > 0.05:
            polys.append(g)
    return inner, polys


def report(layout, verbose=True):
    inner, polys = faces(layout)
    labels = layout["labels"]
    used = set()
    rows = []
    for i, p in enumerate(polys):
        hits = [l for l in labels if p.contains(Point(l["at"]))]
        if len(hits) == 1:
            l = hits[0]
            rows.append((l.get("unit", "-"), l["type"], p.area, i, p.centroid.x, p.centroid.y))
            used.add(id(l))
        else:
            rows.append(("?", "UNLABELLED" if not hits else "MULTI", p.area, i, p.centroid.x, p.centroid.y))
    missing = [l for l in labels if id(l) not in used]
    tot = {}
    for u, t, a, i, cx, cy in rows:
        if isinstance(u, int):
            tot[u] = tot.get(u, 0) + a
    if verbose:
        print("plate", round(OUTLINE.area, 2), "inner", round(inner.area, 2), "cores", round(sum(c.area for c in CORES), 2))
        for r in sorted(rows, key=lambda r: (str(r[0]), r[1])):
            print(f"  unit {str(r[0]):>3} {r[1]:<12} {r[2]:7.2f}  face{r[3]:>3} centroid ({r[4]:.2f},{r[5]:.2f})")
        for u in sorted(tot):
            tgt = DATA["programme"][u]["net_area"]
            print(f"  UNIT {u}: {tot[u]:.2f} / target {tgt}  diff {tot[u]-tgt:+.2f} ({100*(tot[u]-tgt)/tgt:+.1f}%)")
        print("  unlabelled total:", round(sum(r[2] for r in rows if r[0] == "?"), 2))
        if missing:
            print("  LABELS NOT PLACED:", missing)
    return rows, tot, polys
