import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split

outline_pts = [[7.8, 0.05], [2.8, 0.02], [0.14, 0.0], [0.12, 3.17], [0.12, 3.63], [0.07, 11.44], [0.04, 15.79], [0.04, 15.83], [0.0, 22.4], [0.58, 22.4], [0.57, 22.95], [0.57, 23.2], [0.78, 23.21], [0.78, 22.57], [6.02, 22.6], [6.02, 21.6], [6.03, 21.35], [7.19, 21.36], [7.81, 21.36], [7.81, 22.54], [7.8, 23.4], [7.8, 23.65], [7.08, 23.65], [7.08, 23.77], [8.25, 23.78], [8.46, 23.78], [10.0, 23.79], [10.25, 23.79], [10.46, 23.8], [10.47, 22.64], [14.35, 22.66], [15.48, 22.67], [15.48, 23.16], [15.69, 23.16], [15.7, 22.49], [17.38, 22.5], [17.42, 16.44], [17.42, 16.01], [17.46, 9.17], [17.19, 9.17], [15.78, 9.16], [15.78, 9.13], [15.61, 9.13], [8.39, 9.08], [8.14, 9.08], [8.16, 5.53], [8.17, 3.44], [7.78, 3.43]]
outline = Polygon(outline_pts)
cores = [
    Polygon([[7.38, 15.91], [8.76, 15.91], [8.77, 14.82], [7.95, 14.81], [6.42, 14.8], [6.3, 14.8], [6.28, 17.94], [7.36, 17.95], [7.38, 15.98]]),
    Polygon([[8.67, 16.03], [7.48, 16.03], [7.47, 17.88], [8.66, 17.89]]),
    Polygon([[8.11, 14.53], [8.11, 14.16], [8.06, 14.16], [8.06, 13.75], [7.96, 13.75], [7.96, 13.5], [6.57, 13.49], [6.57, 13.74], [6.43, 13.74], [6.42, 14.52], [6.56, 14.52], [6.56, 14.57], [7.95, 14.58], [7.95, 14.52]]),
]

FACADE = 0.35

walls = [
    # unit 0 east boundary
    {"path": [[4.5, 0.35], [4.5, 22.25]], "thickness": 0.15},
    # unit 0 internal
    {"path": [[0.35, 5.3], [4.5, 5.3]], "thickness": 0.0},   # living | kitchen+hall open
    {"path": [[3.4, 5.3], [3.4, 15.2]], "thickness": 0.12},
    {"path": [[0.35, 7.0], [3.4, 7.0]], "thickness": 0.12},
    {"path": [[0.35, 9.0], [3.4, 9.0]], "thickness": 0.12},
    {"path": [[0.35, 11.0], [3.4, 11.0]], "thickness": 0.12},
    {"path": [[0.35, 15.2], [4.5, 15.2]], "thickness": 0.12},
    {"path": [[0.35, 19.4], [4.5, 19.4]], "thickness": 0.15},  # bed2 | balcony-top
    # balcony-east north wall / corridor south end
    {"path": [[4.5, 9.38], [8.16, 9.38]], "thickness": 0.15},
    # public corridor east wall lower (bedC west)
    {"path": [[5.9, 9.38], [5.9, 12.0]], "thickness": 0.2},
    # public corridor east wall upper, jogs around elevator/stair
    {"path": [[5.9, 13.4], [6.32, 13.4], [6.32, 14.8], [6.18, 14.8], [6.18, 16.5]], "thickness": 0.2},
    # corridor north end
    {"path": [[4.5, 16.5], [6.18, 16.5]], "thickness": 0.2},
    # corridor horizontal arm south wall = bedC north wall
    {"path": [[5.9, 12.0], [10.2, 12.0]], "thickness": 0.15},
    # corridor horizontal arm north wall / elevator south
    {"path": [[5.9, 13.4], [8.87, 13.4]], "thickness": 0.2},
    # gap between elevator and staircase
    {"path": [[6.32, 14.69], [8.87, 14.69]], "thickness": 0.22},
    # unused region east / bath2 west
    {"path": [[6.0, 16.5], [6.0, 21.0]], "thickness": 0.2},
    # unit 1 hall west wall (entrance wall, along cores, bath2 east)
    {"path": [[8.8, 12.0], [8.8, 13.4], [8.87, 13.4], [8.87, 18.2], [8.9, 18.2], [8.9, 22.25]], "thickness": 0.2},
    # unit 1 south band
    {"path": [[10.2, 9.38], [10.2, 12.0]], "thickness": 0.12},  # bedC | kitchen
    {"path": [[12.8, 9.38], [12.8, 11.9]], "thickness": 0.0},   # kitchen | living open
    {"path": [[10.2, 11.9], [12.8, 11.9]], "thickness": 0.12},  # kitchen | hall
    {"path": [[12.8, 11.9], [12.8, 13.4]], "thickness": 0.12},  # hall | living
    {"path": [[10.2, 13.4], [17.11, 13.4]], "thickness": 0.15}, # hall/living | bath1/bedD
    {"path": [[10.2, 13.4], [10.2, 18.2]], "thickness": 0.12},  # hall | bath1/WC3
    {"path": [[13.6, 13.4], [13.6, 18.2]], "thickness": 0.15},  # bath1/storeroom | bedD
    {"path": [[10.2, 16.0], [13.6, 16.0]], "thickness": 0.12},  # bath1 | WC3/storeroom
    {"path": [[11.6, 16.0], [11.6, 18.2]], "thickness": 0.12},  # WC3 | storeroom
    {"path": [[6.0, 18.2], [8.9, 18.2]], "thickness": 0.15},    # bath2 south
    {"path": [[10.2, 18.2], [17.11, 18.2]], "thickness": 0.15}, # hall-east south (WC3/storeroom/bedD/bedA arm)
    {"path": [[8.9, 19.3], [14.0, 19.3]], "thickness": 0.12},   # hall-east north (bedB/bedA)
    {"path": [[14.0, 18.2], [14.0, 19.3]], "thickness": 0.12},  # hall-east end | bedA arm
    {"path": [[13.0, 19.3], [13.0, 22.25]], "thickness": 0.15}, # bedB | bedA
    {"path": [[6.0, 21.0], [8.9, 21.0]], "thickness": 0.2},     # bath2 north
    {"path": [[8.9, 22.25], [13.0, 22.25]], "thickness": 0.2},  # bedB north (balcony beyond)
    {"path": [[13.0, 22.15], [17.11, 22.15]], "thickness": 0.2},# bedA north
]

labels = [
    {"at": [2.4, 2.5], "type": "living", "unit": 0},
    {"at": [1.9, 6.1], "type": "kitchen", "unit": 0},
    {"at": [1.9, 8.0], "type": "bathroom", "unit": 0},
    {"at": [1.9, 10.0], "type": "bathroom", "unit": 0},
    {"at": [1.9, 13.1], "type": "bedroom", "unit": 0},
    {"at": [3.95, 12.0], "type": "corridor", "unit": 0},
    {"at": [2.4, 17.3], "type": "bedroom", "unit": 0},
    {"at": [2.4, 20.8], "type": "balcony", "unit": 0},
    {"at": [6.0, 4.5], "type": "balcony", "unit": 0},
    {"at": [5.2, 12.7], "type": "corridor"},
    {"at": [8.0, 10.6], "type": "bedroom", "unit": 1},
    {"at": [11.5, 10.6], "type": "kitchen", "unit": 1},
    {"at": [15.0, 11.4], "type": "living", "unit": 1},
    {"at": [9.5, 15.0], "type": "corridor", "unit": 1},
    {"at": [11.9, 14.7], "type": "bathroom", "unit": 1},
    {"at": [10.9, 17.1], "type": "bathroom", "unit": 1},
    {"at": [12.6, 17.1], "type": "storeroom", "unit": 1},
    {"at": [15.3, 15.8], "type": "bedroom", "unit": 1},
    {"at": [7.4, 19.6], "type": "bathroom", "unit": 1},
    {"at": [11.0, 20.6], "type": "bedroom", "unit": 1},
    {"at": [15.5, 20.6], "type": "bedroom", "unit": 1},
    {"at": [9.5, 22.8], "type": "balcony", "unit": 1},
]

doors = [
    {"at": [4.5, 11.8], "width": 0.95, "kind": "entrance"},
    {"at": [8.8, 12.7], "width": 0.95, "kind": "entrance"},
    {"at": [6.18, 15.5], "width": 1.0, "kind": "room"},
    {"at": [3.4, 8.0], "width": 0.85, "kind": "room"},
    {"at": [3.4, 10.0], "width": 0.85, "kind": "room"},
    {"at": [3.4, 13.0], "width": 0.85, "kind": "room"},
    {"at": [3.95, 15.2], "width": 0.85, "kind": "room"},
    {"at": [2.4, 19.4], "width": 0.85, "kind": "room"},
    {"at": [4.5, 2.5], "width": 0.85, "kind": "room"},
    {"at": [4.5, 6.0], "width": 0.85, "kind": "room"},
    {"at": [9.5, 12.0], "width": 0.85, "kind": "room"},
    {"at": [11.5, 11.9], "width": 0.85, "kind": "room"},
    {"at": [12.8, 12.6], "width": 0.85, "kind": "room"},
    {"at": [15.3, 13.4], "width": 0.85, "kind": "room"},
    {"at": [10.2, 14.5], "width": 0.85, "kind": "room"},
    {"at": [11.0, 19.3], "width": 0.85, "kind": "room"},
    {"at": [13.5, 19.3], "width": 0.85, "kind": "room"},
    {"at": [10.9, 18.2], "width": 0.85, "kind": "room"},
    {"at": [12.6, 18.2], "width": 0.85, "kind": "room"},
    {"at": [8.9, 18.8], "width": 0.85, "kind": "room"},
    {"at": [9.5, 22.25], "width": 0.85, "kind": "room"},
]

layout = {"facade": FACADE, "walls": walls, "labels": labels, "doors": doors}
with open("/home/agent/work/layout.json", "w") as f:
    json.dump(layout, f)

# ---- analysis ----
interior = outline.buffer(-FACADE, join_style=2)
wall_union = unary_union([LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2) for w in walls if w["thickness"] > 0])
core_union = unary_union(cores)
free = interior.difference(wall_union).difference(core_union)
# split along zero-thickness walls (keep parts separate, do not re-union)
parts = list(free.geoms) if free.geom_type == "MultiPolygon" else [free]
for w in walls:
    if w["thickness"] == 0:
        ls = LineString(w["path"])
        new = []
        for g in parts:
            if g.intersects(ls):
                sp = split(g, ls)
                new.extend(sp.geoms if sp.geom_type == "GeometryCollection" else [sp])
            else:
                new.append(g)
        parts = new
rooms = [g for g in parts if g.area > 0.05]

print("plate", round(outline.area, 2), "interior", round(interior.area, 2))
assigned = {}
for lb in labels:
    p = Point(lb["at"])
    hit = [r for r in rooms if r.contains(p)]
    if len(hit) != 1:
        print("LABEL PROBLEM", lb, len(hit))
        continue
    r = hit[0]
    key = id(r)
    if key in assigned:
        print("DOUBLE LABEL", lb, assigned[key])
    assigned[key] = lb

net = {0: 0.0, 1: 0.0}
labeled_area = 0
for r in sorted(rooms, key=lambda g: -g.area):
    lb = assigned.get(id(r))
    b = r.bounds
    if lb:
        print(f"{lb['type']:10s} u{lb.get('unit','-')} area {r.area:6.2f} bounds {tuple(round(v,2) for v in b)}")
        labeled_area += r.area
        if lb.get("unit") is not None and lb["type"] != "balcony":
            net[lb["unit"]] += r.area
    else:
        print(f"UNUSED     area {r.area:6.2f} bounds {tuple(round(v,2) for v in b)}")

facade_band = outline.difference(interior)
covered = unary_union([r for r in rooms if id(r) in assigned] + [wall_union, core_union, facade_band]).intersection(outline).area
print("net unit0", round(net[0], 2), "target 73 (65.7-80.3)")
print("net unit1", round(net[1], 2), "target 116 (104.4-127.6)")
print("coverage", round(covered, 2), "=", round(covered/outline.area*100, 2), "%")
print("unused total", round(outline.area - covered, 2), "limit", round(outline.area*0.05, 2))
