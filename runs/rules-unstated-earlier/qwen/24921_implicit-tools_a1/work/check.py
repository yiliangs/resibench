import json, sys, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize

INPUT = {"floor_id": 24921, "units": 2, "outline": [[7.8, 0.05], [2.8, 0.02], [0.14, 0.0], [0.12, 3.17], [0.12, 3.63], [0.07, 11.44], [0.04, 15.79], [0.04, 15.83], [0.0, 22.4], [0.58, 22.4], [0.57, 22.95], [0.57, 23.2], [0.78, 23.21], [0.78, 22.57], [6.02, 22.6], [6.02, 21.6], [6.03, 21.35], [7.19, 21.36], [7.81, 21.36], [7.81, 22.54], [7.8, 23.4], [7.8, 23.65], [7.08, 23.65], [7.08, 23.77], [8.25, 23.78], [8.46, 23.78], [10.0, 23.79], [10.25, 23.79], [10.46, 23.8], [10.47, 22.64], [14.35, 22.66], [15.48, 22.67], [15.48, 23.16], [15.69, 23.16], [15.7, 22.49], [17.38, 22.5], [17.42, 16.44], [17.42, 16.01], [17.46, 9.17], [17.19, 9.17], [15.78, 9.16], [15.78, 9.13], [15.61, 9.13], [8.39, 9.08], [8.14, 9.08], [8.16, 5.53], [8.17, 3.44], [7.78, 3.43]], "plate_area": 307.38, "cores": [{"type": "staircase", "polygon": [[7.38, 15.91], [8.76, 15.91], [8.77, 14.82], [7.95, 14.81], [6.42, 14.8], [6.3, 14.8], [6.28, 17.94], [7.36, 17.95], [7.38, 15.98]]}, {"type": "shaft", "polygon": [[8.67, 16.03], [7.48, 16.03], [7.47, 17.88], [8.66, 17.89]]}, {"type": "elevator", "polygon": [[8.11, 14.53], [8.11, 14.16], [8.06, 14.16], [8.06, 13.75], [7.96, 13.75], [7.96, 13.5], [6.57, 13.49], [6.57, 13.74], [6.43, 13.74], [6.42, 14.52], [6.56, 14.52], [6.56, 14.57], [7.95, 14.58], [7.95, 14.52]]}], "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 73}, {"unit_index": 1, "rooms": 5.5, "net_area": 116}]}


def core_poly(c):
    p = c["polygon"]
    if isinstance(p, dict):
        return Polygon(p["exterior"], p.get("holes", []))
    return Polygon(p)


def wall_poly(w):
    ls = LineString(w["path"])
    t = w["thickness"]
    if t <= 0:
        return ls.buffer(0.001, cap_style=2, join_style=2)
    return ls.buffer(t / 2.0, cap_style=2, join_style=2)


def analyse(layout, verbose=True):
    facade = layout["facade"]
    outline = Polygon(INPUT["outline"])
    interior = outline.buffer(-facade, join_style=2)
    cores = unary_union([core_poly(c) for c in INPUT["cores"]])
    walls = unary_union([wall_poly(w) for w in layout["walls"]])
    free = interior.difference(walls).difference(cores)
    parts = list(free.geoms) if isinstance(free, MultiPolygon) else [free]
    parts = [p for p in parts if p.area > 0.05]
    labels = layout["labels"]
    out = []
    used = set()
    for p in parts:
        hits = [i for i, l in enumerate(labels) if p.contains(Point(l["at"]))]
        out.append((p, hits))
        used.update(hits)
    if verbose:
        print("plate", round(outline.area, 2), "interior", round(interior.area, 2),
              "cores", round(cores.area, 2), "walls", round(walls.intersection(interior).area, 2))
        tot = {}
        for p, hits in sorted(out, key=lambda t: -t[0].area):
            if len(hits) == 1:
                l = labels[hits[0]]
                key = (l.get("unit"), l["type"])
                tot[key] = tot.get(key, 0) + p.area
                print(f"area {p.area:7.2f}  bounds {tuple(round(v,2) for v in p.bounds)}  {l['type']} unit={l.get('unit')}")
            else:
                print(f"area {p.area:7.2f}  bounds {tuple(round(v,2) for v in p.bounds)}  LABELS={hits}")
        for i, l in enumerate(labels):
            if i not in used:
                print("LABEL NOT IN ANY SPACE:", l)
        print("--- totals by (unit,type)")
        for k, v in sorted(tot.items(), key=lambda kv: str(kv[0])):
            print(k, round(v, 2))
        nets = {}
        for (u, t), v in tot.items():
            if u is not None and t != "balcony":
                nets[u] = nets.get(u, 0) + v
        for pr in INPUT["programme"]:
            u = pr["unit_index"]
            print(f"unit {u}: net {nets.get(u,0):.2f} target {pr['net_area']} diff {nets.get(u,0)-pr['net_area']:+.2f}")
        unlab = sum(p.area for p, h in out if not h)
        print("unlabelled area", round(unlab, 2))
    return parts, out, interior, cores, walls


if __name__ == "__main__":
    if len(sys.argv) > 1:
        analyse(json.load(open(sys.argv[1])))
    else:
        outline = Polygon(INPUT["outline"])
        print("outline area", outline.area, "valid", outline.is_valid)
        for f in (0.2, 0.25, 0.3):
            print("facade", f, "interior", round(outline.buffer(-f, join_style=2).area, 2))
        for c in INPUT["cores"]:
            print(c["type"], round(core_poly(c).area, 2), core_poly(c).bounds)
