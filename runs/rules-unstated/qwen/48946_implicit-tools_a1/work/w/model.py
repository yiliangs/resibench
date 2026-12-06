import json, math, copy
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, transform
from geo import OUT, CORES, DATA, to_global, to_local

F = 0.30

def build(walls, labels, doors, facade=F):
    """walls: list of (path_design, thickness). Returns global json + analysis."""
    # shared rounding of junction points
    cache = {}
    def G(p):
        key = (round(p[0], 4), round(p[1], 4))
        if key not in cache:
            g = to_global((p[0] - 4.81, p[1] + 10.43))
            cache[key] = (round(g[0], 2), round(g[1], 2))
        return cache[key]
    gwalls = [{"path": [list(G(p)) for p in path], "thickness": t} for path, t in walls]
    glabels = [{"at": list(G(l["at"])), "type": l["type"], **({"unit": l["unit"]} if "unit" in l else {})} for l in labels]
    gdoors = [{"at": list(G(d["at"])), "width": d["width"], "kind": d["kind"]} for d in doors]
    return {"facade": facade, "walls": gwalls, "labels": glabels, "doors": gdoors}

def analyse(js):
    f = js["facade"]
    inner = OUT.buffer(-f, join_style=2)
    band = OUT.difference(inner)
    bands = [band]
    for w in js["walls"]:
        ls = LineString(w["path"])
        t = w["thickness"]
        if t <= 0:
            bands.append(ls.buffer(0.0005, cap_style=2, join_style=2))
        else:
            bands.append(ls.buffer(t / 2.0, cap_style=2, join_style=2))
    wb = unary_union(bands)
    cu = unary_union(CORES)
    free = OUT.difference(wb).difference(cu)
    polys = [g for g in (free.geoms if hasattr(free, "geoms") else [free]) if g.area > 1e-6]
    # assign labels
    res = []
    used = set()
    for l in js["labels"]:
        p = Point(l["at"])
        hit = None
        for i, g in enumerate(polys):
            if g.contains(p):
                hit = i
                break
        if hit is None:
            res.append((l, None, 0.0))
        else:
            if hit in used:
                res.append((l, "DUP", polys[hit].area))
            used.add(hit)
            res.append((l, hit, polys[hit].area))
    unl = [g.area for i, g in enumerate(polys) if i not in used]
    unit_areas = {}
    for l, i, a in res:
        if i is not None and i != "DUP" and "unit" in l:
            if l["type"] != "balcony":
                unit_areas[l["unit"]] = unit_areas.get(l["unit"], 0) + a
    cov = 1.0 - sum(unl) / OUT.area
    return {"res": res, "polys": polys, "unit_areas": unit_areas,
            "unlabeled": sorted(unl, reverse=True), "coverage": cov,
            "free": free, "wallband": wb, "cores": cu}

def report(js, targets=(84, 74, 57, 84)):
    a = analyse(js)
    print("coverage %.4f  unlabeled %s" % (a["coverage"], ["%.2f" % x for x in a["unlabeled"][:8]]))
    tot = 0
    for u in range(4):
        ar = a["unit_areas"].get(u, 0)
        tot += ar
        print("  unit %d: %6.2f  (target %d, dev %+.2f)" % (u, ar, targets[u], ar - targets[u]))
    print("  total %.2f / 299" % tot)
    for l, i, ar in a["res"]:
        if i is None:
            print("  !! LABEL MISS", l)
        elif i == "DUP":
            print("  !! DUP LABEL", l)
    return a
