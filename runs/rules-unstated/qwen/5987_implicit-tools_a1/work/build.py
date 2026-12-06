import json, math
from collections import defaultdict
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import geom
from geom import OUT, CORES, plot

O = (14.61, 0.0)
U = (-0.3666, 0.9305)
V = (0.9305, 0.3666)

def to_xy(s, t):
    return (round(O[0] + s*U[0] + t*V[0], 2), round(O[1] + s*U[1] + t*V[1], 2))

def to_st(x, y):
    dx, dy = x-O[0], y-O[1]
    return (dx*U[0]+dy*U[1], dx*V[0]+dy*V[1])

CORES_ST = [Polygon([to_st(*p) for p in c.exterior.coords]) for c in CORES]
INNER_ST = Polygon([to_st(*p) for p in OUT.buffer(-0.3).exterior.coords])

ROOMS = []
def R(unit, typ, *boxes):
    ROOMS.append([unit, typ, unary_union([box(*b) for b in boxes])])

# public
R(None, "corridor", (9.0, 6.8, 12.6, 16.6), (12.6, 8.6, 14.2, 16.6))    # 0 landing S
R(None, "corridor", (26.8, 5.6, 31.6, 16.6))                           # 1 landing N
# unit 0
R(0, "corridor", (-1, 6.2, 9.0, 7.4), (6.4, 4.6, 9.0, 6.2), (8.0, 7.4, 9.0, 8.6))  # 2
R(0, "bedroom", (-1, -2, 4.0, 6.2))                                    # 3
R(0, "bedroom", (4.0, -2, 6.4, 6.2))                                   # 4
R(0, "bathroom", (6.4, -2, 8.0, 4.6))                                  # 5
R(0, "storeroom", (8.0, -2, 9.0, 4.6))                                 # 6
R(0, "living", (-1, 7.4, 5.6, 10.6))                                   # 7
R(0, "kitchen", (5.6, 7.4, 8.0, 10.6), (8.0, 8.6, 9.0, 10.6))           # 8
R(0, "balcony", (-1, 10.6, 9.0, 22), (9.0, 16.6, 12.5, 19.1))          # 9
# unit 1
R(1, "corridor", (9.0, 5.6, 15.8, 6.8), (12.6, 6.8, 14.2, 8.6), (14.2, 7.4, 18.6, 8.6), (14.2, 6.8, 15.8, 7.4))  # 10
R(1, "bedroom", (9.0, -2, 12.4, 5.6))                                  # 11
R(1, "bedroom", (12.4, -2, 15.8, 5.6))                                 # 12
R(1, "bedroom", (15.8, -2, 18.6, 7.4))                                 # 13
R(1, "living", (14.2, 8.6, 18.6, 13.8))                                # 14
R(1, "kitchen", (14.2, 13.8, 16.6, 16.6))                              # 15
R(1, "bathroom", (16.6, 13.8, 18.6, 16.6))                             # 16
# unit 3
R(3, "corridor", (18.6, 6.2, 26.8, 7.4), (18.6, 7.4, 26.8, 8.6))       # 17
R(3, "bedroom", (18.6, -2, 21.6, 6.2))                                 # 18
R(3, "bedroom", (21.6, -2, 25.6, 6.2))                                 # 19
R(3, "living", (18.6, 8.6, 24.0, 12.6))                                # 20
R(3, "kitchen", (18.6, 12.6, 22.2, 15.0))                              # 21
R(3, "bathroom", (22.2, 12.6, 24.0, 15.0))                             # 22
R(3, "balcony", (24.0, 8.6, 26.8, 22), (18.6, 15.0, 24.0, 22), (26.8, 16.6, 31.6, 22))  # 24
R(3, "balcony", (25.6, -2, 26.8, 6.2), (26.8, -2, 31.6, 5.6))            # 25
# unit 2
R(2, "corridor", (31.6, 5.6, 41, 6.8))                                 # 26
R(2, "bedroom", (31.6, -2, 34.4, 5.6))                                 # 27
R(2, "bedroom", (34.4, -2, 37.2, 5.6), (37.2, -2, 41, 2.0))            # 28
R(2, "bathroom", (37.2, 2.0, 38.6, 5.6))                               # 29
R(2, "storeroom", (38.6, 2.0, 41, 5.6))                                # 30
R(2, "kitchen", (31.6, 6.8, 34.6, 12.6))                               # 30
R(2, "bedroom", (31.6, 12.6, 33.6, 22))                                # 31
R(2, "living", (34.6, 6.8, 37.5, 12.6))                                # 33
R(2, "bathroom", (34.6, 12.6, 36.4, 16.6))                             # 33
R(2, "dining", (37.5, 6.8, 41, 11.6))                                  # 35
R(2, "balcony", (33.6, 16.6, 37.5, 22), (37.5, 11.6, 41, 22), (36.4, 12.6, 37.5, 16.6), (33.6, 12.6, 34.6, 16.6))  # 35

OPEN = {(7, 8), (14, 15), (20, 21), (30, 32), (32, 34)}

DOORS_ST = [
    (9.0, 8.0, 1.0, "entrance"), (12.6, 7.45, 1.0, "entrance"),
    (26.8, 8.0, 1.0, "entrance"), (31.6, 6.2, 1.0, "entrance"),
    (9.45, 11.1, 0.9, "room"), (12.0, 8.16, 0.9, "room"),
    (29.0, 11.08, 0.9, "room"), (28.3, 9.1, 0.9, "room"),
    (1.5, 6.2, 0.8, "room"), (5.2, 6.2, 0.8, "room"), (7.2, 4.6, 0.7, "room"),
    (8.5, 4.6, 0.7, "room"), (2.5, 7.4, 0.9, "room"), (7.0, 10.6, 0.9, "room"),
    (2.5, 10.6, 0.9, "room"),
    (10.7, 5.6, 0.8, "room"), (14.1, 5.6, 0.8, "room"), (17.2, 7.4, 0.8, "room"),
    (16.0, 8.6, 0.9, "room"), (17.6, 13.8, 0.7, "room"),
    (20.1, 6.2, 0.8, "room"), (23.1, 6.2, 0.8, "room"), (21.0, 8.6, 0.9, "room"),
    (23.1, 12.6, 0.7, "room"), (20.5, 15.0, 0.9, "room"), (24.0, 10.5, 0.9, "room"),
    (25.6, 2.5, 0.9, "room"),
    (33.0, 5.6, 0.8, "room"), (35.8, 5.6, 0.8, "room"), (37.9, 5.6, 0.7, "room"),
    (39.2, 5.6, 0.8, "room"), (33.0, 6.8, 0.9, "room"), (36.0, 6.8, 0.9, "room"),
    (39.0, 6.8, 0.9, "room"), (32.6, 12.6, 0.8, "room"), (35.0, 12.6, 0.7, "room"),
    (33.6, 18.5, 0.9, "room"), (39.0, 11.6, 0.9, "room"),
    (34.6, 9.5, 0.9, "room"), (37.5, 9.5, 0.9, "room"),
]

def clipped():
    out = []
    for u, typ, p in ROOMS:
        q = p.intersection(INNER_ST)
        for c in CORES_ST:
            q = q.difference(c)
        out.append([u, typ, q])
    return out

def lines_of(g):
    if g.is_empty: return []
    if g.geom_type == "LineString": return [g]
    if g.geom_type == "MultiLineString": return list(g.geoms)
    if g.geom_type == "GeometryCollection": return [x for x in g.geoms if x.geom_type == "LineString"]
    return []

def gen_walls(polys):
    walls = []
    for i in range(len(polys)):
        for j in range(i+1, len(polys)):
            ui, ti, pi = polys[i]; uj, tj, pj = polys[j]
            for l in lines_of(pi.intersection(pj)):
                if l.length < 0.25: continue
                t = 0.0 if (i, j) in OPEN or (j, i) in OPEN else (0.2 if ui != uj else 0.12)
                walls.append({"path": [to_xy(*c) for c in l.coords], "thickness": t})
    for k, c in enumerate(CORES_ST):
        ring = LineString(c.exterior.coords)
        for i, (u, t, p) in enumerate(polys):
            for l in lines_of(ring.intersection(p.boundary)):
                if l.length > 0.25:
                    walls.append({"path": [to_xy(*cc) for cc in l.coords], "thickness": 0.2})
    return walls

def main():
    polys = clipped()
    for i in range(len(polys)):
        for j in range(i+1, len(polys)):
            a = polys[i][2].intersection(polys[j][2]).area
            if a > 0.01: print("OVERLAP", i, j, round(a,2))
    walls = gen_walls(polys)
    buffers = unary_union([LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2) for w in walls if w["thickness"] > 0])
    net = defaultdict(float)
    labels = []
    for i, (u, typ, p) in enumerate(polys):
        space = p.difference(buffers)
        if space.is_empty or space.area < 0.05:
            print("EMPTY", i, u, typ); continue
        if u is not None and typ != "balcony":
            net[u] += space.area
        pt = space.representative_point()
        labels.append({"at": to_xy(pt.x, pt.y), "type": typ, **({"unit": u} if u is not None else {})})
        print(f"{i:2d} u={u} {typ:9s} net={space.area:6.2f}")
    print("NET", {k: round(v, 1) for k, v in sorted(net.items())}, "targets {0:92,1:117,2:117,3:93}")
    used = unary_union([p for _, _, p in polys] + CORES_ST)
    unused = INNER_ST.difference(used)
    print("unused", round(unused.area, 2), "coverage%", round(100*(OUT.area-unused.area)/OUT.area, 2))
    for g in (unused.geoms if unused.geom_type == "MultiPolygon" else [unused]):
        if g.area > 0.4: print("  unused patch", round(g.area, 2), tuple(round(v, 1) for v in g.bounds))
    doors = [{"at": to_xy(s, t), "width": w, "kind": k} for (s, t, w, k) in DOORS_ST]
    for d, (s, t, w, k) in zip(doors, DOORS_ST):
        p = Point(*to_xy(s, t))
        ok = any(LineString(wl["path"]).distance(p) < 0.03 for wl in walls)
        if not ok: print("DOOR NOT ON WALL", s, t)
        for wl in walls:
            ls = LineString(wl["path"])
            if ls.distance(p) < 0.03:
                d = ls.project(p)
                if d < w/2 - 0.01 or d > ls.length - w/2 + 0.01:
                    print("DOOR OVERHANG", s, t, round(d,2), round(ls.length,2), w)
    out = {"facade": 0.3, "walls": walls, "labels": labels, "doors": doors}
    json.dump(out, open("/home/agent/work/layout.json", "w"))
    plot("/home/agent/work/layout.png", walls=walls, labels=labels, doors=doors)
    print("wrote layout.json", len(walls), "walls", len(labels), "labels", len(doors), "doors")

if __name__ == "__main__":
    main()
