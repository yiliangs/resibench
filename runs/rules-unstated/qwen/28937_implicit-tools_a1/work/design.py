import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize

OUTLINE = [[1.41,3.96],[1.39,5.51],[1.33,8.98],[1.27,11.96],[1.26,11.96],[1.25,12.41],[0.07,12.39],[0.0,16.32],[0.1,16.33],[0.57,16.33],[0.57,16.38],[1.39,16.39],[1.39,16.35],[2.01,16.36],[2.01,16.41],[4.12,16.45],[4.13,16.28],[11.28,16.41],[15.4,16.48],[15.4,16.31],[15.38,16.31],[15.47,11.17],[15.48,10.92],[15.48,10.68],[15.56,6.58],[15.66,0.55],[15.67,0.41],[15.67,0.24],[9.07,0.13],[2.26,0.0],[2.26,0.04],[0.25,0.0],[0.25,0.25],[0.32,0.25],[0.28,2.27],[0.25,3.94]]
CORES = [
 {"type":"staircase","polygon":[[7.59,8.89],[8.16,8.9],[8.16,8.87],[8.2,8.87],[8.2,8.85],[9.66,8.88],[9.7,6.17],[7.64,6.14]]},
 {"type":"elevator","polygon":[[9.63,10.48],[9.65,9.05],[8.32,9.03],[8.3,10.46]]},
]

FACADE = 0.4

def W(path, t):
    return {"path": path, "thickness": t}

def build():
    walls = []
    # core enclosure
    walls.append(W([[7.52,6.06],[9.78,6.06],[9.78,8.96],[7.52,8.96],[7.52,6.06]], 0.16))
    walls.append(W([[8.22,8.96],[9.78,8.96],[9.78,10.56],[8.22,10.56],[8.22,8.96]], 0.16))
    # corridor / demising
    walls.append(W([[12.36,5.0],[12.36,10.64]], 0.2))
    walls.append(W([[9.78,5.0],[12.36,5.0]], 0.2))
    walls.append(W([[12.36,6.0],[15.6,6.0]], 0.2))
    walls.append(W([[1.3,10.64],[15.5,10.64]], 0.2))
    # unit 0
    walls.append(W([[3.4,0.3],[3.4,4.8]], 0.12))
    walls.append(W([[6.2,0.3],[6.2,4.8]], 0.12))
    walls.append(W([[0.3,4.8],[8.8,4.8]], 0.12))
    walls.append(W([[6.2,3.4],[8.8,3.4]], 0.12))
    walls.append(W([[8.8,0.3],[8.8,3.4]], 0.0))
    walls.append(W([[8.8,3.4],[8.8,6.06]], 0.12))
    walls.append(W([[9.78,5.0],[9.78,6.06]], 0.16))
    walls.append(W([[1.3,5.95],[7.52,5.95]], 0.12))
    walls.append(W([[4.6,5.95],[4.6,10.64]], 0.12))
    walls.append(W([[4.6,7.1],[7.52,7.1]], 0.12))
    walls.append(W([[5.9,7.1],[5.9,10.64]], 0.12))
    # unit 1
    walls.append(W([[5.8,11.74],[15.5,11.74]], 0.12))    # hall / living+kitchen
    walls.append(W([[9.0,11.74],[9.0,16.2]], 0.0))        # kitchen / living open
    walls.append(W([[5.8,11.74],[5.8,16.2]], 0.12))       # hall-west / kitchen
    walls.append(W([[4.6,10.64],[4.6,16.2]], 0.12))       # bed2 / hall-west
    walls.append(W([[2.4,12.4],[4.6,12.4]], 0.12))        # bed2 / storage
    walls.append(W([[2.4,12.4],[2.4,16.2]], 0.12))        # bed2 / bath+store
    walls.append(W([[2.4,14.0],[4.6,14.0]], 0.12))        # storage / bath
    labels = [
        {"at":[12.0,2.5],"type":"living","unit":0},
        {"at":[7.5,1.8],"type":"kitchen","unit":0},
        {"at":[2.0,2.5],"type":"bedroom","unit":0},
        {"at":[4.8,2.5],"type":"bedroom","unit":0},
        {"at":[3.0,8.3],"type":"bedroom","unit":0},
        {"at":[6.6,9.0],"type":"bathroom","unit":0},
        {"at":[5.2,9.0],"type":"storeroom","unit":0},
        {"at":[7.5,4.1],"type":"storeroom","unit":0},
        {"at":[4.0,5.4],"type":"corridor","unit":0},
        {"at":[6.0,6.5],"type":"corridor","unit":0},
        {"at":[10.8,8.0],"type":"corridor"},
        {"at":[12.5,13.5],"type":"living","unit":1},
        {"at":[7.4,14.5],"type":"kitchen","unit":1},
        {"at":[10.0,11.2],"type":"corridor","unit":1},
        {"at":[2.0,11.5],"type":"bedroom","unit":1},
        {"at":[13.5,8.0],"type":"bedroom","unit":1},
        {"at":[3.5,15.0],"type":"bathroom","unit":1},
        {"at":[3.5,13.2],"type":"storeroom","unit":1},
    ]
    doors = [
        {"at":[10.8,5.0],"width":0.95,"kind":"entrance"},
        {"at":[10.8,10.64],"width":0.95,"kind":"entrance"},
        {"at":[9.78,7.4],"width":0.9,"kind":"room"},
        {"at":[9.78,9.75],"width":0.9,"kind":"room"},
        {"at":[2.0,4.8],"width":0.8,"kind":"room"},
        {"at":[4.8,4.8],"width":0.8,"kind":"room"},
        {"at":[8.8,5.4],"width":0.8,"kind":"room"},
        {"at":[3.0,5.95],"width":0.8,"kind":"room"},
        {"at":[6.0,5.95],"width":0.8,"kind":"room"},
        {"at":[4.6,6.5],"width":0.8,"kind":"room"},
        {"at":[5.2,7.1],"width":0.7,"kind":"room"},
        {"at":[6.6,7.1],"width":0.7,"kind":"room"},
        {"at":[7.5,3.4],"width":0.7,"kind":"room"},
        {"at":[13.6,10.64],"width":0.8,"kind":"room"},
        {"at":[12.0,11.74],"width":0.9,"kind":"room"},
        {"at":[7.7,11.74],"width":0.8,"kind":"room"},
        {"at":[4.6,11.5],"width":0.8,"kind":"room"},
        {"at":[4.6,13.2],"width":0.7,"kind":"room"},
        {"at":[4.6,15.0],"width":0.7,"kind":"room"},
    ]
    return {"facade":FACADE,"walls":walls,"labels":labels,"doors":doors}

def measure(layout, verbose=True):
    outline = Polygon(OUTLINE)
    facade_band = outline.difference(outline.buffer(-layout["facade"]))
    core_polys = [Polygon(c["polygon"]) for c in CORES]
    wall_geoms = []
    zero_lines = []
    for w in layout["walls"]:
        ls = LineString(w["path"])
        if w["thickness"] <= 0:
            zero_lines.append(ls)
            continue
        wall_geoms.append(ls.buffer(w["thickness"]/2.0, cap_style=2, join_style=2))
    occupied = unary_union([facade_band]+core_polys+wall_geoms)
    free = outline.difference(occupied)
    regions = list(polygonize(unary_union([free.boundary]+zero_lines)))
    regions = [r for r in regions if outline.contains(r.representative_point())]
    result = []
    used = set()
    for lab in layout["labels"]:
        p = Point(lab["at"])
        hits = [i for i,r in enumerate(regions) if r.contains(p)]
        if not hits:
            result.append((lab, 0.0, "NO REGION"))
            continue
        i = hits[0]
        result.append((lab, regions[i].area, ""))
        used.add(i)
    unlabeled = [(i, r.area, r.centroid.x, r.centroid.y) for i,r in enumerate(regions) if i not in used and r.area > 0.05]
    unit_totals = {}
    for lab, a, note in result:
        u = lab.get("unit", "public")
        unit_totals[u] = unit_totals.get(u, 0) + a
    covered = unary_union([occupied]+[regions[i] for i in used]).area
    if verbose:
        print("plate", round(outline.area,2))
        for lab, a, note in result:
            print(f"  {lab['type']:10s} u{lab.get('unit','-')} {a:7.2f} {note}")
        print("unit totals:", {k: round(v,2) for k,v in unit_totals.items()})
        print("unlabeled:", [(round(a,2), round(x,2), round(y,2)) for i,a,x,y in unlabeled])
        print("coverage %:", round(100*covered/outline.area, 2))
    return unit_totals, regions

if __name__ == "__main__":
    lay = build()
    measure(lay)
    json.dump(lay, open("/home/agent/work/layout.json","w"), indent=1)
