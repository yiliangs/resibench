import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPoint
from shapely.ops import unary_union, substring
from geom import to_uv, to_xy, r2, outline_uv, cores_uv, PROGRAMME

FAC = 0.28

def R(u0, v0, u1, v1):
    return box(u0, v0, u1, v1)

# rooms: name -> (unit, type, polygon, open_to list)
ROOMS = {}
def room(name, unit, typ, poly, open_to=()):
    ROOMS[name] = dict(unit=unit, typ=typ, poly=poly, open_to=list(open_to))

# ---------------- U2 ----------------
room("u2_living", 2, "living", R(-0.99, 10.36, 3.6, 15.2), ["u2_kitchen"])
room("u2_kitchen", 2, "kitchen", R(3.6, 11.5, 7.4, 15.2), ["u2_living"])
room("u2_bed1", 2, "bedroom", R(-0.51, 15.2, 3.6, 19.8))
room("u2_bed2", 2, "bedroom", R(-1.47, 19.8, 2.4, 25.47))
room("u2_bed3", 2, "bedroom", R(2.4, 20.0, 8.0, 25.47))
room("u2_bath1", 2, "bathroom", R(4.5, 15.2, 7.4, 18.0))
room("u2_store", 2, "storeroom", R(4.5, 18.0, 7.4, 19.0))
room("u2_hall", 2, "corridor", unary_union([R(3.6, 15.2, 4.5, 20.0), R(2.2, 19.8, 3.6, 20.0), R(4.5, 19.0, 8.0, 20.0), R(7.4, 11.5, 8.0, 19.0)]))
room("u2_bath2", 2, "bathroom", R(8.0, 18.99, 9.97, 23.42))
# ---------------- U0 ----------------
room("u0_living", 0, "living", R(9.9, 9.21, 13.5, 13.7), ["u0_kitchen"])
room("u0_kitchen", 0, "kitchen", R(9.9, 13.7, 13.5, 16.0), ["u0_living"])
room("u0_bed1", 0, "bedroom", unary_union([R(13.5, 9.21, 17.5, 14.0), R(16.91, 7.72, 17.5, 9.21)]))
room("u0_bath1", 0, "bathroom", R(13.5, 14.0, 17.5, 16.9))
room("u0_store", 0, "storeroom", R(8.0, 11.5, 9.9, 15.2))
room("u0_hallW", 0, "corridor", R(8.0, 15.2, 9.9, 16.9))
room("u0_hallS", 0, "corridor", R(9.9, 16.0, 13.5, 16.9))
# ---------------- U1 ----------------
room("u1_living", 1, "living", R(17.5, 7.72, 21.2, 12.4), ["u1_kitchen"])
room("u1_kitchen", 1, "kitchen", unary_union([R(17.5, 12.4, 21.2, 15.6), R(17.5, 15.6, 18.8, 16.9)]), ["u1_living", "u1_dining"])
room("u1_bed1", 1, "bedroom", R(21.2, 7.6, 24.95, 12.4))
room("u1_bath1", 1, "bathroom", R(22.2, 12.4, 24.95, 16.9))
room("u1_hall", 1, "corridor", unary_union([R(16.0, 16.9, 18.8, 18.99), R(16.0, 18.99, 17.2, 22.33)]))
room("u1_hallE", 1, "corridor", R(21.2, 12.4, 22.2, 16.9))
room("u1_dining", 1, "dining", unary_union([R(18.8, 15.6, 21.09, 18.99), R(21.09, 16.9, 24.95, 20.64)]), ["u1_kitchen"])
room("u1_bath2", 1, "bathroom", R(14.63, 18.99, 16.0, 22.33))
room("u1_bed2", 1, "bedroom", R(17.2, 18.99, 21.09, 22.33))
# ---------------- U4 ----------------
room("u4_living", 4, "living", R(24.95, 6.49, 29.6, 12.9))
room("u4_bed1", 4, "bedroom", R(24.95, 12.9, 28.5, 18.19))
room("u4_hall1", 4, "corridor", R(28.5, 12.9, 29.6, 18.19))
room("u4_hall2", 4, "corridor", R(29.6, 9.4, 37.5, 10.4))
room("u4_bed2", 4, "bedroom", R(29.8, 5.3, 33.7, 9.4))
room("u4_kitchen", 4, "kitchen", R(33.7, 5.3, 37.5, 9.4))
room("u4_bath1", 4, "bathroom", R(34.95, 10.4, 37.5, 14.5))
room("u4_bath2", 4, "bathroom", R(29.6, 12.06, 30.98, 18.19))
# ---------------- U3 ----------------
room("u3_living", 3, "living", R(43.1, 4.18, 46.98, 12.1), ["u3_kitchen"])
room("u3_bed1", 3, "bedroom", R(37.5, 4.18, 43.1, 9.1))
room("u3_kitchen", 3, "kitchen", R(37.5, 9.1, 43.1, 12.1), ["u3_living"])
room("u3_hall", 3, "corridor", unary_union([R(37.5, 12.1, 46.98, 13.3), R(44.5, 13.3, 45.5, 16.3)]))
room("u3_store2", 3, "storeroom", R(37.5, 14.6, 39.2, 16.3))
room("u3_bed3", 3, "bedroom", R(39.2, 13.3, 42.8, 20.39))
room("u3_bath1", 3, "bathroom", R(42.8, 16.3, 45.5, 20.39))
room("u3_bath2", 3, "bathroom", R(42.8, 13.3, 44.5, 16.3))
room("u3_bed2", 3, "bedroom", R(45.5, 13.3, 48.56, 18.09))
room("u3_balcU", 3, "balcony", R(46.98, 10.18, 48.56, 13.3))
room("u3_balcV", 3, "balcony", R(48.56, 13.95, 50.15, 18.09))
# ---------------- public corridors ----------------
CW = Polygon([(8, 17.1), (12, 17.1), (12, 16.7), (14.2, 16.7), (14.2, 17.1), (16.0, 17.1), (16.0, 18.99), (8, 18.99)])
CE = unary_union([R(29.7, 10.6, 34.85, 11.86), R(31.6, 11.86, 33.6, 13.79), R(33.6, 10.6, 34.85, 16.15), R(34.85, 14.6, 39.0, 16.15), R(37.5, 13.3, 39.4, 14.6)])
room("cw", None, "corridor", CW)
room("ce", None, "corridor", CE)

# core walls (manual, uv centerline, thickness)
CORE_WALLS = [
    ([(9.97, 18.79), (9.97, 21.45)], 0.2),
    ([(9.99, 21.45), (9.99, 23.42)], 0.2),
    ([(12.03, 21.45), (12.03, 23.42)], 0.2),
    ([(10.09, 21.35), (11.93, 21.35)], 0.2),
    ([(14.63, 18.79), (14.63, 23.42)], 0.2),
    ([(8.115, 21.955), (8.115, 23.425)], 0.15),
    ([(8.465, 21.955), (8.465, 23.425)], 0.15),
    ([(8.115, 21.955), (8.465, 21.955)], 0.15),
    ([(8.115, 23.425), (8.465, 23.425)], 0.15),
    ([(4.715, 21.065), (4.715, 24.225)], 0.15),
    ([(5.075, 21.065), (5.075, 24.225)], 0.15),
    ([(4.715, 21.065), (5.075, 21.065)], 0.15),
    ([(4.715, 24.225), (5.075, 24.225)], 0.15),
    ([(9.995, 14.105), (9.995, 17.305)], 0.15),
    ([(10.365, 14.105), (10.365, 17.305)], 0.15),
    ([(9.995, 14.105), (10.365, 14.105)], 0.15),
    ([(9.995, 17.305), (10.365, 17.305)], 0.15),
    ([(12.135, 18.325), (12.135, 18.685)], 0.15),
    ([(14.075, 18.325), (14.075, 18.685)], 0.15),
    ([(12.135, 18.325), (14.075, 18.325)], 0.15),
    ([(12.135, 18.685), (14.075, 18.685)], 0.15),
    ([(17.395, 18.335), (17.395, 19.045)], 0.15),
    ([(17.815, 18.335), (17.815, 19.045)], 0.15),
    ([(17.395, 18.335), (17.815, 18.335)], 0.15),
    ([(17.395, 19.045), (17.815, 19.045)], 0.15),
    ([(31.5, 12.06), (31.5, 19.11)], 0.2),
    ([(31.105, 11.985), (31.105, 16.415)], 0.15),
    ([(31.475, 11.985), (31.475, 16.415)], 0.15),
    ([(31.105, 11.985), (31.475, 11.985)], 0.15),
    ([(31.105, 16.415), (31.475, 16.415)], 0.15),
    ([(31.5, 13.89), (33.5, 13.89)], 0.2),
    ([(31.5, 16.02), (33.5, 16.02)], 0.2),
    ([(33.545, 16.075), (33.545, 16.445)], 0.15),
    ([(35.825, 16.075), (35.825, 16.445)], 0.15),
    ([(33.545, 16.075), (35.825, 16.075)], 0.15),
    ([(33.545, 16.445), (35.825, 16.445)], 0.15),
    ([(38.385, 14.305), (38.385, 14.635)], 0.15),
    ([(39.035, 14.305), (39.035, 14.635)], 0.15),
    ([(38.385, 14.305), (39.035, 14.305)], 0.15),
    ([(38.385, 14.635), (39.035, 14.635)], 0.15),
    ([(43.725, 16.965), (43.725, 19.305)], 0.15),
    ([(44.085, 16.965), (44.085, 19.305)], 0.15),
    ([(43.725, 16.965), (44.085, 16.965)], 0.15),
    ([(43.725, 19.305), (44.085, 19.305)], 0.15),
    ([(33.5, 13.99), (33.5, 16.0)], 0.2),
    ([(34.95, 10.5), (34.95, 14.7)], 0.2),
    ([(10.07, 18.69), (14.55, 18.69)], 0.2),
    ([(35.75, 16.45), (39.1, 16.45)], 0.2),
    ([(33.6, 16.05), (35.75, 16.05)], 0.2),
    ([(39.1, 16.25), (39.1, 20.5)], 0.2),
]

def edge_segments(poly):
    """return list of (p0, p1) directed edges of polygon exterior(s)"""
    segs = []
    polys = poly.geoms if hasattr(poly, "geoms") else [poly]
    for p in polys:
        cs = list(p.exterior.coords)
        for a, b in zip(cs[:-1], cs[1:]):
            if Point(a).distance(Point(b)) > 0.02:
                segs.append((a, b))
    return segs

def other_side(seg, poly):
    (a, b) = seg
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    # exterior rings are CCW in shapely? ensure normal points outward
    p_out = Point(mx + nx * 0.06, my + ny * 0.06)
    p_in = Point(mx - nx * 0.06, my - ny * 0.06)
    if poly.contains(p_in):
        return p_out, (nx, ny)
    return p_in, (-nx, -ny)

def gen_walls():
    walls = {}
    names = list(ROOMS)
    for name in names:
        r = ROOMS[name]
        poly = r["poly"]
        for seg in edge_segments(poly):
            p_out, n = other_side(seg, poly)
            if poly.contains(p_out):
                continue
            # facade?
            if outline_uv.boundary.distance(p_out) < 0.32 and not outline_uv.contains(p_out):
                continue
            if outline_uv.boundary.distance(Point((seg[0][0]+seg[1][0])/2, (seg[0][1]+seg[1][1])/2)) < 0.05:
                continue
            # core?
            if any(cp.contains(p_out) or cp.boundary.distance(p_out) < 0.12 for _, cp in cores_uv):
                continue
            nb = None
            for other in names:
                if other == name:
                    continue
                if ROOMS[other]["poly"].contains(p_out):
                    nb = other
                    break
            a, b = seg
            key = tuple(sorted([(round(a[0], 3), round(a[1], 3)), (round(b[0], 3), round(b[1], 3))]))
            if key in walls:
                continue
            if nb:
                ra, rb = ROOMS[name], ROOMS[nb]
                if nb in r["open_to"] or name in ROOMS[nb]["open_to"]:
                    t = 0.0
                elif ra["unit"] != rb["unit"]:
                    t = 0.2
                elif ra["unit"] is None or rb["unit"] is None:
                    t = 0.2
                else:
                    t = 0.1
            else:
                t = 0.2
            walls[key] = (seg, t)
    return walls

def build():
    facade_band = outline_uv.difference(outline_uv.buffer(-FAC))
    gw = gen_walls()
    wall_polys = []
    for (seg, t) in list(gw.values()) + CORE_WALLS:
        if t == 0:
            continue
        ls = LineString(seg)
        wall_polys.append(ls.buffer(t / 2, cap_style=2, join_style=2))
    walls_u = unary_union(wall_polys)
    cores_u = unary_union([p for _, p in cores_uv])
    free = outline_uv.difference(facade_band).difference(walls_u).difference(cores_u)
    comps = [g for g in (free.geoms if hasattr(free, "geoms") else [free]) if g.area > 0.05]
    return facade_band, walls_u, cores_u, comps, gw

_FREE = None
def _free_comps():
    global _FREE
    if _FREE is None:
        _, _, _, comps, _ = build()
        _FREE = comps
    return _FREE

LABEL_OVERRIDE = {"u3_hall": (42.0, 12.7), "u0_hallW": (8.8, 16.0), "u0_hallS": (11.5, 16.4),
                  "u1_hall": (17.0, 17.9), "u1_hallE": (21.7, 14.6), "u4_hall1": (29.0, 15.5),
                  "u4_hall2": (33.0, 9.9), "u2_hall": (4.0, 18.0), "ce": (37.0, 15.4), "cw": (12.5, 18.0)}

def room_label_pt(name):
    poly = ROOMS[name]["poly"]
    if name in LABEL_OVERRIDE:
        p = Point(LABEL_OVERRIDE[name])
        for g in _free_comps():
            if g.contains(p):
                return (p.x, p.y)
    cands = [poly.representative_point(), poly.centroid]
    # grid fallback
    minx, miny, maxx, maxy = poly.bounds
    for i in range(1, 6):
        for j in range(1, 6):
            cands.append(Point(minx + (maxx - minx) * i / 6, miny + (maxy - miny) * j / 6))
    for p in cands:
        if not poly.contains(p):
            continue
        for g in _free_comps():
            if g.contains(p):
                return (p.x, p.y)
    p = poly.representative_point()
    return (p.x, p.y)

def report():
    facade_band, walls_u, cores_u, comps, gw = build()
    net = {i: 0.0 for i in range(5)}
    print("components:", len(comps))
    matched = {}
    for name, r in ROOMS.items():
        pt = Point(room_label_pt(name))
        hit = [g for g in comps if g.contains(pt)]
        if not hit:
            print("  NO COMP for", name)
            continue
        g = hit[0]
        matched.setdefault(id(g), []).append(name)
        if r["unit"] is not None and r["typ"] != "balcony":
            net[r["unit"]] += g.area / len([n for n in ROOMS if False]) if False else 0
    # area per component, assign unit by first room
    comp_area = {}
    for g in comps:
        ns = matched.get(id(g), [])
        comp_area[id(g)] = (g, ns)
    for g in comps:
        ns = matched.get(id(g), [])
        if not ns:
            print("  unassigned comp area %.2f at %s" % (g.area, tuple(round(c, 1) for c in g.centroid.coords[0])))
            continue
        units = set(ROOMS[n]["unit"] for n in ns)
        types = set(ROOMS[n]["typ"] for n in ns)
        if len(ns) > 1:
            # check open connectivity
            ok = True
            for n in ns:
                if not any(o in ns for o in ROOMS[n]["open_to"]) and not any(n in ROOMS[o]["open_to"] for o in ns):
                    ok = False
            if not ok or len(units) > 1:
                print("  LEAK MERGED:", ns, "area %.1f" % g.area)
        u = ROOMS[ns[0]]["unit"]
        if u is not None and ROOMS[ns[0]]["typ"] != "balcony":
            net[u] += g.area
    for i in range(5):
        tgt = PROGRAMME[i]["net_area"]
        print(f"U{i}: net {net[i]:.1f} (target {tgt}, {100*(net[i]/tgt-1):+.1f}%)")
    claimed = sum(g.area for g in comps if id(g) in matched)
    cover = (claimed + walls_u.area + cores_u.area + facade_band.area) / outline_uv.area
    print(f"coverage {100*cover:.1f}%")
    for name, r in ROOMS.items():
        pt = Point(room_label_pt(name))
        hit = [g for g in comps if g.contains(pt)]
        a = hit[0].area if hit else 0
        print(f"  {name:12s} {r['typ']:9s} u{r['unit']} area {a:6.1f}")
    return comps

# doors: (uv point, width, kind)
DOORS = [
    ((8.0, 18.0), 1.0, "entrance"),
    ((8.8, 17.0), 1.0, "entrance"),
    ((16.0, 18.0), 1.0, "entrance"),
    ((29.6, 11.2), 1.0, "entrance"),
    ((39.1, 17.0), 1.0, "entrance"),
    ((12.0, 18.69), 1.0, "room"),
    ((37.0, 16.45), 1.0, "room"),
    # U2
    ((4.0, 15.2), 0.9, "room"), ((3.6, 16.5), 0.9, "room"),
    ((2.4, 19.9), 0.9, "room"), ((4.0, 20.0), 0.9, "room"),
    ((7.4, 16.5), 0.9, "room"), ((7.4, 18.5), 0.9, "room"),
    ((8.0, 19.5), 0.9, "room"),
    # U0
    ((11.0, 16.0), 0.9, "room"), ((13.5, 11.5), 0.9, "room"),
    ((13.5, 16.4), 0.9, "room"), ((8.8, 15.2), 0.9, "room"), ((9.9, 13.0), 0.9, "room"),
    # U1
    ((18.0, 16.9), 0.9, "room"), ((21.2, 14.5), 0.9, "room"), ((21.7, 12.4), 0.9, "room"),
    ((22.2, 14.0), 0.9, "room"), ((16.0, 20.5), 0.9, "room"),
    ((17.2, 20.5), 0.9, "room"), ((18.8, 17.5), 0.9, "room"),
    # U4
    ((29.0, 12.9), 0.9, "room"), ((29.6, 9.9), 0.9, "room"), ((28.5, 15.5), 0.9, "room"),
    ((29.6, 16.0), 0.9, "room"), ((31.7, 9.4), 0.9, "room"),
    ((35.6, 9.4), 0.9, "room"), ((36.2, 10.4), 0.9, "room"),
    # U3
    ((43.1, 6.5), 0.9, "room"), ((41.0, 12.1), 0.9, "room"),
    ((45.0, 12.1), 0.9, "room"),
    ((46.5, 13.3), 0.9, "room"), ((41.0, 13.3), 0.9, "room"),
    ((45.2, 16.3), 0.9, "room"), ((44.5, 15.0), 0.9, "room"),
    ((46.98, 11.5), 0.9, "room"), ((48.56, 16.0), 0.9, "room"), ((39.2, 15.5), 0.9, "room"),
]

def extend(seg, e=0.1):
    a, b = seg
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    if L < 1e-6:
        return seg
    ux, uy = dx / L, dy / L
    return ((a[0] - ux * e, a[1] - uy * e), (b[0] + ux * e, b[1] + uy * e))

def emit():
    gw = gen_walls()
    walls = []
    for (seg, t) in list(gw.values()) + CORE_WALLS:
        if t == 0:
            walls.append({"path": [r2(to_xy(seg[0])), r2(to_xy(seg[1]))], "thickness": 0})
            continue
        seg2 = extend(seg, 0.1)
        walls.append({"path": [r2(to_xy(seg2[0])), r2(to_xy(seg2[1]))], "thickness": t})
    labels = []
    for name, r in ROOMS.items():
        at = room_label_pt(name)
        d = {"at": r2(to_xy(at)), "type": r["typ"]}
        if r["unit"] is not None:
            d["unit"] = r["unit"]
        labels.append(d)
    doors = [{"at": r2(to_xy(at)), "width": wd, "kind": k} for at, wd, k in DOORS]
    obj = {"facade": FAC, "walls": walls, "labels": labels, "doors": doors}
    with open("layout.json", "w") as f:
        json.dump(obj, f)
    print("wrote layout.json:", len(walls), "walls,", len(labels), "labels,", len(doors), "doors")

if __name__ == "__main__":
    import sys
    report()
    if "--emit" in sys.argv:
        emit()
