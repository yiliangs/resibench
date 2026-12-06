import json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

OUTLINE = [[17.38,0.02],[13.79,0.0],[13.79,0.28],[9.87,0.25],[9.03,0.25],[5.51,0.23],[5.22,0.22],[5.22,0.38],[4.3,0.37],[1.95,0.36],[1.59,0.35],[1.59,0.43],[0.37,0.42],[0.02,0.42],[0.01,1.51],[0.0,3.64],[0.2,3.64],[0.18,7.03],[0.15,11.2],[0.51,11.2],[0.51,11.02],[5.1,11.05],[5.1,11.23],[7.33,11.24],[8.56,11.25],[10.05,11.26],[10.16,11.26],[13.74,11.28],[13.74,11.22],[13.75,10.93],[13.72,10.93],[13.72,10.6],[13.73,10.19],[17.54,10.22],[18.94,10.22],[20.89,10.24],[22.68,10.25],[22.67,10.63],[22.67,11.39],[25.99,11.41],[26.43,11.41],[31.24,11.44],[31.24,11.22],[32.34,11.22],[35.85,11.24],[35.85,11.45],[36.21,11.45],[36.22,10.29],[36.26,3.79],[36.43,3.79],[36.44,2.85],[36.45,0.68],[34.86,0.67],[34.86,0.46],[34.53,0.46],[34.53,0.54],[32.34,0.52],[31.31,0.52],[31.31,0.39],[29.01,0.37],[27.39,0.36],[26.63,0.36],[23.69,0.34],[22.74,0.33],[22.74,0.06],[20.85,0.04],[18.36,0.03],[18.23,0.03]]
CORES = [Polygon([[8.3,5.8],[10.56,5.81],[10.59,0.59],[8.34,0.57]]),
         Polygon([[25.9,5.91],[28.08,5.92],[28.11,0.7],[25.93,0.69]])]
TARGETS = {0:74, 1:67, 2:66, 3:73}

FACADE = float(sys.argv[1]) if len(sys.argv)>1 else 0.38
T  = float(sys.argv[2]) if len(sys.argv)>2 else 0.15   # internal partitions
T2 = float(sys.argv[3]) if len(sys.argv)>3 else 0.15   # middle-unit partitions
D  = float(sys.argv[4]) if len(sys.argv)>4 else 0.25   # demising / stair-side walls
XDIV = float(sys.argv[5]) if len(sys.argv)>5 else 18.2 # demising unit1/unit2

def W(path, t):
    return {"path": path, "thickness": t}

walls = [
    W([[8.3,0.5],[8.3,11.1]], D),
    W([[10.65,0.5],[10.65,11.1]], D),
    W([[25.85,0.5],[25.85,11.2]], D),
    W([[28.1,0.5],[28.1,11.2]], D),
    W([[8.3,5.95],[10.65,5.95]], 0.3),
    W([[25.85,6.0],[28.1,6.0]], 0.3),
    W([[XDIV,0.2],[XDIV,10.05]], D),

    # ---- unit 0 ----
    W([[5.0,0.4],[5.0,5.4]], T),
    W([[5.0,7.2],[5.0,11.1]], T),
    W([[0.2,5.4],[8.3,5.4]], T),
    W([[0.2,7.2],[8.3,7.2]], T),
    W([[3.2,5.4],[3.2,7.2]], T),
    W([[5.0,3.2],[8.3,3.2]], 0),

    # ---- unit 1 ----
    W([[12.7,2.8],[12.7,7.2]], T2),
    W([[12.7,0.5],[12.7,2.8]], 0),
    W([[10.65,2.8],[12.7,2.8]], T2),
    W([[10.65,4.0],[12.7,4.0]], T2),
    W([[12.7,4.9],[XDIV,4.9]], T2),
    W([[10.65,7.2],[14.9,7.2]], T2),
    W([[14.9,4.9],[14.9,10.0]], T2),

    # ---- unit 2 ----
    W([[23.8,2.8],[23.8,7.2]], T2),
    W([[23.8,0.5],[23.8,2.8]], 0),
    W([[23.8,2.8],[25.85,2.8]], T2),
    W([[23.8,4.0],[25.85,4.0]], T2),
    W([[XDIV,4.9],[23.8,4.9]], T2),
    W([[21.6,7.2],[25.85,7.2]], T2),
    W([[21.6,4.9],[21.6,10.0]], T2),

    # ---- unit 3 ----
    W([[31.4,0.7],[31.4,5.4]], T),
    W([[31.4,7.2],[31.4,11.2]], T),
    W([[28.1,5.4],[36.1,5.4]], T),
    W([[28.1,7.2],[36.1,7.2]], T),
    W([[33.0,5.4],[33.0,7.2]], T),
    W([[28.1,3.3],[31.4,3.3]], 0),
]

labels = [
    {"at":[9.45,8.5], "type":"corridor"},
    {"at":[27.0,8.5], "type":"corridor"},
    {"at":[2.6,3.0],  "type":"living",   "unit":0},
    {"at":[6.6,1.9],  "type":"kitchen",  "unit":0},
    {"at":[6.6,4.3],  "type":"dining",   "unit":0},
    {"at":[1.7,6.4],  "type":"bathroom", "unit":0},
    {"at":[5.8,6.4],  "type":"corridor", "unit":0},
    {"at":[2.6,9.2],  "type":"bedroom",  "unit":0},
    {"at":[6.6,9.2],  "type":"bedroom",  "unit":0},
    {"at":[11.6,1.8], "type":"kitchen",  "unit":1},
    {"at":[15.4,2.7], "type":"living",   "unit":1},
    {"at":[11.6,3.5], "type":"storeroom","unit":1},
    {"at":[11.6,5.5], "type":"corridor", "unit":1},
    {"at":[13.8,6.0], "type":"bathroom", "unit":1},
    {"at":[16.5,7.5], "type":"bedroom",  "unit":1},
    {"at":[12.8,9.2], "type":"bedroom",  "unit":1},
    {"at":[24.9,1.8], "type":"kitchen",  "unit":2},
    {"at":[21.0,2.7], "type":"living",   "unit":2},
    {"at":[24.9,3.5], "type":"storeroom","unit":2},
    {"at":[24.9,5.5], "type":"corridor", "unit":2},
    {"at":[22.7,6.0], "type":"bathroom", "unit":2},
    {"at":[19.9,7.5], "type":"bedroom",  "unit":2},
    {"at":[23.5,9.2], "type":"bedroom",  "unit":2},
    {"at":[33.8,3.0], "type":"living",   "unit":3},
    {"at":[29.7,2.0], "type":"kitchen",  "unit":3},
    {"at":[29.7,4.3], "type":"dining",   "unit":3},
    {"at":[34.6,6.4], "type":"bathroom", "unit":3},
    {"at":[30.5,6.4], "type":"corridor", "unit":3},
    {"at":[33.8,9.2], "type":"bedroom",  "unit":3},
    {"at":[29.7,9.2], "type":"bedroom",  "unit":3},
]

doors = [
    {"at":[9.45,5.95], "width":1.0, "kind":"room"},
    {"at":[27.0,6.0],  "width":1.0, "kind":"room"},
    {"at":[8.3,6.6],   "width":0.9, "kind":"entrance"},
    {"at":[10.65,6.6], "width":0.9, "kind":"entrance"},
    {"at":[25.85,6.6], "width":0.9, "kind":"entrance"},
    {"at":[28.1,6.6],  "width":0.9, "kind":"entrance"},
    # unit 0
    {"at":[4.1,5.4], "width":0.85, "kind":"room"},
    {"at":[6.6,5.4], "width":0.85, "kind":"room"},
    {"at":[4.1,7.2], "width":0.85, "kind":"room"},
    {"at":[6.6,7.2], "width":0.85, "kind":"room"},
    {"at":[3.2,6.3], "width":0.8,  "kind":"room"},
    # unit 1
    {"at":[11.6,4.0],  "width":0.7,  "kind":"room"},  # storeroom-hall
    {"at":[12.7,4.45], "width":0.7,  "kind":"room"},  # hall-living
    {"at":[12.7,6.0],  "width":0.8,  "kind":"room"},  # bath-hall
    {"at":[11.6,7.2],  "width":0.85, "kind":"room"},  # bed1-hall
    {"at":[16.5,4.9],  "width":0.85, "kind":"room"},  # bed2-living
    # unit 2
    {"at":[24.9,4.0],  "width":0.7,  "kind":"room"},
    {"at":[23.8,4.45], "width":0.7,  "kind":"room"},
    {"at":[23.8,6.0],  "width":0.8,  "kind":"room"},
    {"at":[24.9,7.2],  "width":0.85, "kind":"room"},
    {"at":[20.0,4.9],  "width":0.85, "kind":"room"},
    # unit 3
    {"at":[32.2,5.4], "width":0.85, "kind":"room"},
    {"at":[29.6,5.4], "width":0.85, "kind":"room"},
    {"at":[32.2,7.2], "width":0.85, "kind":"room"},
    {"at":[29.6,7.2], "width":0.85, "kind":"room"},
    {"at":[33.0,6.3], "width":0.8,  "kind":"room"},
]

layout = {"facade": FACADE, "walls": walls, "labels": labels, "doors": doors}

def analyse(layout, verbose=True):
    outline = Polygon(OUTLINE)
    inner = outline.buffer(-layout["facade"], join_style=2)
    bands = []
    for w in layout["walls"]:
        t = w["thickness"] if w["thickness"] > 0 else 0.0002
        bands.append(LineString(w["path"]).buffer(t/2, cap_style=2, join_style=2))
    wall_union = unary_union(bands)
    core_union = unary_union(CORES)
    free = inner.difference(wall_union).difference(core_union)
    faces = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area > 0.02]
    res = []
    used = set()
    for lab in layout["labels"]:
        p = Point(lab["at"])
        hit = None
        for i,f in enumerate(faces):
            if f.contains(p):
                hit = i; break
        if hit is None:
            res.append((lab, None, 0.0))
        else:
            if hit in used:
                print("DUPLICATE LABEL in same face:", lab)
            used.add(hit)
            res.append((lab, faces[hit], faces[hit].area))
    unit_areas = {}
    for lab, f, a in res:
        u = lab.get("unit")
        if u is not None:
            unit_areas[u] = unit_areas.get(u,0)+a
    if verbose:
        for lab,f,a in res:
            print(f'{str(lab.get("unit","pub")):>4} {lab["type"]:<10} {a:6.2f}  {"OK" if f is not None else "LABEL NOT IN ANY FACE"}')
        for u,t in TARGETS.items():
            print(f'  unit {u}: {unit_areas.get(u,0):.2f} vs {t}  ({(unit_areas.get(u,0)-t)/t*100:+.1f}%)')
        unl = [f for i,f in enumerate(faces) if i not in used]
        print("unlabeled faces:", [(round(f.area,2), [round(c,2) for c in f.centroid.coords[0]]) for f in unl])
        facade_band = outline.difference(inner)
        covered = sum(f.area for f in faces) + wall_union.intersection(inner).area + core_union.intersection(outline).area + facade_band.area
        print(f'coverage incl facade: {covered/outline.area*100:.2f}%')
    return res, faces, unit_areas

def check_doors(layout, faces, res):
    import numpy as np
    lab_of = {}
    for lab, f, a in res:
        if f is not None:
            for i, fc in enumerate(faces):
                if fc is f:
                    lab_of[i] = lab
    core_union = unary_union(CORES)
    def side_id(pt):
        for i, f in enumerate(faces):
            if f.contains(pt):
                return ("face", i)
        for ci, c in enumerate(CORES):
            if c.contains(pt):
                return ("core", ci)
        return ("none", -1)
    edges = []
    ok = True
    for d in layout["doors"]:
        p = Point(d["at"])
        hit = None
        for w in layout["walls"]:
            if w["thickness"] <= 0:
                continue
            band = LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2)
            if band.contains(p):
                hit = w; break
        if hit is None:
            print("DOOR NOT IN ANY WALL:", d); ok = False; continue
        # direction of segment containing p
        path = hit["path"]
        seg = None
        for a, b in zip(path[:-1], path[1:]):
            ls = LineString([a, b])
            if ls.distance(p) < 1e-6:
                seg = (a, b); break
        if seg is None:
            print("DOOR NOT ON SEGMENT:", d); ok = False; continue
        import math
        dx, dy = seg[1][0]-seg[0][0], seg[1][1]-seg[0][1]
        L = math.hypot(dx, dy); dx, dy = dx/L, dy/L
        nx, ny = -dy, dx
        t = hit["thickness"]
        sides = []
        for sgn in (1, -1):
            ids = set()
            for s in np.linspace(-d["width"]/2+0.02, d["width"]/2-0.02, 7):
                pt = Point(d["at"][0]+dx*s+nx*sgn*(t/2+0.04), d["at"][1]+dy*s+ny*sgn*(t/2+0.04))
                ids.add(side_id(pt))
            if len(ids) != 1:
                print("DOOR OPENING CROSSES SPACES:", d, ids); ok = False
            sides.append(next(iter(ids)) if ids else ("none", -1))
        a, b = sides
        if a[0] == "none" or b[0] == "none":
            print("DOOR SIDE NOT A SPACE:", d, sides); ok = False
        edges.append((a, b, d))
        names = []
        for s in sides:
            if s[0] == "face":
                l = lab_of.get(s[1], {})
                names.append(f'{l.get("unit","pub")}:{l.get("type")}')
            else:
                names.append(s[0])
        print(f'door {d["kind"]:<8} {d["at"]} w={d["width"]}: ' + " <-> ".join(names))
    # open-plan connections across zero-thickness walls
    for w in layout["walls"]:
        if w["thickness"] == 0:
            ls = LineString(w["path"])
            import math
            a, b = w["path"][0], w["path"][-1]
            dx, dy = b[0]-a[0], b[1]-a[1]
            L = math.hypot(dx, dy); nx, ny = -dy/L, dx/L
            m = ls.interpolate(0.5, normalized=True)
            s1 = side_id(Point(m.x+nx*0.05, m.y+ny*0.05))
            s2 = side_id(Point(m.x-nx*0.05, m.y-ny*0.05))
            edges.append((s1, s2, {"kind": "open"}))
    # connectivity from public corridors
    nodes = set()
    for a, b, d in edges:
        nodes.add(a); nodes.add(b)
    adj = {}
    for a, b, d in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    starts = [n for n in nodes if n[0] == "face" and lab_of.get(n[1], {}).get("type") == "corridor" and "unit" not in lab_of.get(n[1], {})]
    seen = set(starts)
    stack = list(starts)
    while stack:
        n = stack.pop()
        for m in adj.get(n, []):
            if m not in seen:
                seen.add(m); stack.append(m)
    for i, f in enumerate(faces):
        if ("face", i) not in seen:
            print("UNREACHABLE SPACE:", lab_of.get(i)); ok = False
    print("door/connectivity check:", "PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    res, faces, ua = analyse(layout)
    check_doors(layout, faces, res)
    with open("/home/agent/work/layout.json","w") as f:
        json.dump(layout, f)
