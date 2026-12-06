import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
from local import to_world, to_local, eu, ev, origin

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
F = 0.40
interior = outline.buffer(-F, join_style=2)
cores = [(c['type'], Polygon(c['polygon'])) for c in data['cores']]

# ---- layout parameters (local u,v) ----
X0 = 18.0     # unit0 / unit2 strip
M  = 27.7     # unit2 / unit4
X5 = 37.8     # unit4 strip / unit5
CB0, CB1 = 8.2, 9.64   # corridor B
CA0, CA1 = 8.2, 9.60   # corridor A
STB_W, STB_E = 13.51, 19.15
STA_W, STA_E = 36.22, 41.83

walls = []   # (path_local, thickness)
doors = []   # (at_local, width, kind)
labels = []  # (at_local, type, unit)

def W(pts, t):
    walls.append((pts, t))
def H(u0, u1, v, t):
    W([(u0, v), (u1, v)], t)
def V(u, v0, v1, t):
    W([(u, v0), (u, v1)], t)
def D(u, v, w, k):
    doors.append(((u, v), w, k))
def L(u, v, typ, unit=None):
    labels.append(((u, v), typ, unit))

# ================= spine / demising =================
H(0, 19.15, CB0, 0.2)          # south units | corridor B
H(0, 13.51, CB1, 0.2)          # unit1 | corridor B
H(13.51, 19.15, 9.64, 0.2)     # stair B south core wall
H(36.22, 55.32, CA0, 0.2)      # south units | corridor A
H(36.25, 41.83, 9.60, 0.2)     # stair A south core wall
H(41.83, 55.32, CA1, 0.2)      # unit3 | corridor A
V(X0, 0, CB0, 0.3)             # unit0 | unit2 strip
V(19.15, CB0, 15.33, 0.2)      # unit2 | corridor B / stair B east
V(13.51, 9.64, 11.40, 0.2)     # unit1 | stair B west
H(13.51, 14.34, 11.40, 0.2)
V(14.34, 11.40, 15.33, 0.2)    # unit1 | stair B / elevator
V(M, 0, 15.33, 0.3)            # unit2 | unit4
V(36.22, CA0, 15.33, 0.2)      # unit4 | corridor A / stair A west
V(X5, 0, CA0, 0.3)             # unit4 strip | unit5
V(41.83, 9.60, 11.41, 0.2)     # unit3 | stair A east
H(40.95, 41.83, 11.58, 0.2)
V(40.95, 11.58, 15.33, 0.2)    # unit3 | stair A
# corridor end walls
V(0.0, CB0, CB1, 0.2)
V(55.32, CA0, CA1, 0.2)

# core perimeter walls (ensure every core edge facing a unit/corridor has a wall)
for typ, poly in cores:
    coords = list(poly.exterior.coords)
    loc = [to_local(p) for p in coords]
    W(loc, 0.2)

# ================= UNIT 0  (u 0..18, v 0..8.2) =================
V(3.6, 0, 6.6, 0.15)           # bed1 | bed2
V(7.0, 0, 6.6, 0.15)           # bed2 | bed3
V(10.2, 0, 6.6, 0.15)          # bed3 | bath1
V(12.4, 0, 6.6, 0.15)          # bath1 | kitchen/living
H(12.4, 15.2, 2.9, 0.0)        # kitchen open living
V(15.2, 0, 2.9, 0.15)          # kitchen | living tab
H(0, 12.4, 6.6, 0.15)          # hall | beds/bath1
H(12.4, 15.2, 6.6, 0.0)        # living open hall
H(15.2, 18.0, 6.6, 0.15)       # bath2 south wall
V(15.2, 6.6, 8.2, 0.15)        # hall | bath2
D(12.0, 8.2, 1.0, 'entrance')
D(1.8, 6.6, 0.85, 'room')      # bed1
D(4.0, 6.6, 0.85, 'room')      # bed2
D(8.6, 6.6, 0.85, 'room')      # bed3
D(10.65, 6.6, 0.85, 'room')    # bath1 from hall
D(15.2, 7.4, 0.85, 'room')     # bath2 from hall
L(6.0, 7.4, 'corridor', 0)
L(16.6, 7.4, 'bathroom', 0)
L(1.8, 3.0, 'bedroom', 0)
L(5.3, 3.0, 'bedroom', 0)
L(8.6, 3.0, 'bedroom', 0)
L(11.3, 3.0, 'bathroom', 0)
L(13.8, 1.4, 'kitchen', 0)
L(15.0, 4.5, 'living', 0)

# ================= UNIT 1  (pocket) =================
V(4.2, 9.64, 15.33, 0.15)      # bed | living
V(10.0, 9.64, 12.4, 0.0)       # kitchen open living
V(10.0, 12.4, 15.33, 0.15)     # bath | living
H(10.0, 14.34, 12.4, 0.15)     # kitchen | bath
H(13.51, 14.34, 11.40, 0.15)
D(7.0, 9.64, 1.0, 'entrance')
D(4.2, 12.0, 0.85, 'room')
D(10.0, 13.8, 0.85, 'room')
L(2.0, 12.5, 'bedroom', 1)
L(7.0, 12.5, 'living', 1)
L(11.7, 10.8, 'kitchen', 1)
L(12.0, 13.9, 'bathroom', 1)

# ================= UNIT 3  (west pocket) =================
V(51.5, 9.60, 15.33, 0.15)
V(45.5, 9.60, 12.4, 0.0)
V(45.5, 12.4, 15.33, 0.15)
H(40.95, 45.5, 12.4, 0.15)
H(40.95, 41.83, 11.58, 0.15)
D(48.0, 9.60, 1.0, 'entrance')
D(51.5, 12.0, 0.85, 'room')
D(45.5, 13.8, 0.85, 'room')
L(53.6, 12.5, 'bedroom', 3)
L(48.5, 12.5, 'living', 3)
L(43.5, 10.8, 'kitchen', 3)
L(43.0, 13.9, 'bathroom', 3)

# ================= UNIT 5  (u 37.8..55.72, v 0..8.2, rectangular rooms) =================
V(52.12, 0, 6.6, 0.15)         # bed1 | bed2
V(48.72, 0, 6.6, 0.15)         # bed2 | bed3
V(45.32, 0, 6.6, 0.15)         # bed3 | bath1
V(42.65, 0, 6.6, 0.15)         # bath1 | kitchen/dining (on facade notch line)
V(40.52, 0, 2.9, 0.15)         # living | kitchen
V(40.52, 2.9, 6.6, 0.0)        # living open dining
H(40.52, 42.65, 2.9, 0.15)     # kitchen | dining
H(42.65, 55.72, 6.6, 0.15)     # hall | beds/bath1
H(40.52, 42.65, 6.6, 0.0)      # dining open hall
H(37.8, 40.52, 6.6, 0.15)      # bath2 south wall
V(40.52, 6.6, 8.2, 0.15)       # hall | bath2
D(42.0, 8.2, 1.0, 'entrance')
D(53.92, 6.6, 0.85, 'room')    # bed1
D(51.72, 6.6, 0.85, 'room')    # bed2
D(47.02, 6.6, 0.85, 'room')    # bed3
D(44.0, 6.6, 0.85, 'room')     # bath1 from hall
D(40.52, 7.4, 0.85, 'room')    # bath2 from hall
D(41.5, 2.9, 0.85, 'room')     # kitchen from dining
L(49.72, 7.4, 'corridor', 5)
L(39.12, 7.4, 'bathroom', 5)
L(53.92, 3.0, 'bedroom', 5)
L(50.42, 3.0, 'bedroom', 5)
L(47.02, 3.0, 'bedroom', 5)
L(44.0, 3.0, 'bathroom', 5)
L(41.5, 1.4, 'kitchen', 5)
L(41.5, 4.5, 'dining', 5)
L(39.0, 3.0, 'living', 5)

# ================= UNIT 2  (strip store + full, horizontal hall) =================
V(19.15, 0, 8.2, 0.15)         # store | bed1 / hall
H(19.15, 27.7, 6.6, 0.15)      # hall south wall
H(20.7, 27.7, 8.2, 0.15)       # hall north wall (east of tab)
V(20.7, 8.2, 9.64, 0.15)       # tab hall east wall
H(19.15, 20.7, 9.64, 0.15)     # tab hall north wall
V(22.0, 0, 6.6, 0.15)          # bed1 | bed2
V(24.85, 0, 6.6, 0.15)         # bed2 | bed3
V(23.5, 8.2, 11.0, 0.0)        # kitchen open living
H(19.15, 23.5, 11.0, 0.15)     # kitchen | baths
V(22.1, 11.0, 15.33, 0.15)     # bath1 | bath2
V(23.5, 11.0, 15.33, 0.15)     # bath2 | living
D(19.15, 8.9, 1.0, 'entrance')
D(19.15, 7.4, 0.85, 'room')    # store
D(20.5, 6.6, 0.85, 'room')     # bed1
D(23.4, 6.6, 0.85, 'room')     # bed2
D(26.3, 6.6, 0.85, 'room')     # bed3
D(22.0, 8.2, 0.85, 'room')     # kitchen
D(25.6, 8.2, 1.2, 'room')      # living
D(22.1, 13.0, 0.85, 'room')    # bath1 (via bath2)
D(23.5, 13.0, 0.85, 'room')    # bath2 (via living)
L(23.0, 7.4, 'corridor', 2)
L(19.9, 8.9, 'corridor', 2)
L(18.5, 4.0, 'storeroom', 2)
L(20.5, 3.0, 'bedroom', 2)
L(23.4, 3.0, 'bedroom', 2)
L(26.3, 3.0, 'bedroom', 2)
L(22.0, 9.8, 'kitchen', 2)
L(20.5, 13.0, 'bathroom', 2)
L(22.8, 13.0, 'bathroom', 2)
L(25.6, 12.0, 'living', 2)

# ================= UNIT 4  (full + strip store, mirror) =================
V(36.22, 0, 8.2, 0.15)         # store | bed1 / hall
H(27.7, 36.22, 6.6, 0.15)      # hall south
H(27.7, 34.6, 8.2, 0.15)       # hall north (west of tab)
V(34.6, 8.2, 9.60, 0.15)       # tab hall west wall
H(34.6, 36.22, 9.60, 0.15)     # tab hall north wall
V(33.37, 0, 6.6, 0.15)         # bed1 | bed2
V(30.52, 0, 6.6, 0.15)         # bed2 | bed3
V(31.9, 8.2, 11.0, 0.0)        # kitchen open living
H(31.9, 36.22, 11.0, 0.15)     # kitchen | baths
V(33.2, 11.0, 15.33, 0.15)     # bath2 | bath1
V(31.9, 11.0, 15.33, 0.15)     # living | bath2
D(36.22, 8.9, 1.0, 'entrance')
D(36.22, 7.4, 0.85, 'room')    # store
D(34.8, 6.6, 0.85, 'room')     # bed1
D(31.9, 6.6, 0.85, 'room')     # bed2
D(29.1, 6.6, 0.85, 'room')     # bed3
D(33.2, 8.2, 0.85, 'room')     # kitchen
D(29.8, 8.2, 1.2, 'room')      # living
D(33.2, 13.0, 0.85, 'room')    # bath1 (via bath2)
D(31.9, 13.0, 0.85, 'room')    # bath2 (via living)
L(31.5, 7.4, 'corridor', 4)
L(35.4, 8.9, 'corridor', 4)
L(37.0, 4.0, 'storeroom', 4)
L(34.8, 3.0, 'bedroom', 4)
L(31.9, 3.0, 'bedroom', 4)
L(29.1, 3.0, 'bedroom', 4)
L(33.2, 9.8, 'kitchen', 4)
L(34.8, 13.0, 'bathroom', 4)
L(32.5, 13.0, 'bathroom', 4)
L(29.8, 12.0, 'living', 4)

# corridor labels
L(10.0, 8.9, 'corridor')
L(45.0, 8.9, 'corridor')
# core doors
D(16.0, 9.58, 1.2, 'room')
D(39.0, 9.55, 1.2, 'room')

# ---- convert to world ----
def cw(pts):
    return [to_world(u, v) for u, v in pts]

out = {"facade": F, "walls": [], "labels": [], "doors": []}
for pts, t in walls:
    out["walls"].append({"path": cw(pts), "thickness": t})
for (u, v), typ, unit in labels:
    d = {"at": to_world(u, v), "type": typ}
    if unit is not None:
        d["unit"] = unit
    out["labels"].append(d)
for (u, v), w, k in doors:
    out["doors"].append({"at": to_world(u, v), "width": w, "kind": k})

json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('wrote layout.json', len(out['walls']), 'walls', len(out['labels']), 'labels', len(out['doors']), 'doors')
