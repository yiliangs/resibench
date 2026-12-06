import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
TH = 56.72
th = math.radians(TH)
d = np.array([math.cos(th), math.sin(th)])
nv = np.array([math.sin(th), -math.cos(th)])
OFF_U, OFF_V = 5.55, 3.644

def uv2xy(p):
    u, v = p[0] + OFF_U, p[1] - OFF_V
    q = u*d + v*nv
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

def xy2uv(p):
    p = np.array(p, float)
    return [float(p@d) - OFF_U, float(p@nv) + OFF_V]

OUT = Polygon(D['outline'])
OUT_UV = Polygon([xy2uv(p) for p in D['outline']])
CORES_UV = []
for c in D['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        CORES_UV.append((c['type'], Polygon([xy2uv(p) for p in poly['exterior']],
                        [[xy2uv(p) for p in h] for h in poly.get('holes', [])])))
    else:
        CORES_UV.append((c['type'], Polygon([xy2uv(p) for p in poly])))

FACADE = 0.3

def facade_end(p, direction):
    """march outward from p; if we leave the outline within 1.2 m, stop 0.1 inside"""
    p = np.array(p, float); direction = np.array(direction, float)
    direction = direction/np.linalg.norm(direction)
    last = p.copy()
    for i in range(1, 151):
        q = p + direction*(0.02*i)
        if not OUT_UV.contains(Point(q)):
            return list(last - direction*0.02)
        last = q
    return list(p)

# ---------------- wall definitions in uv ----------------
# each: (path, thickness)
W = []
def wall(path, t, e0=False, e1=False):
    W.append((path, t, e0, e1))

def vwall(u, v0, v1, t, e0=False, e1=False):
    wall([[u, v0], [u, v1]], t, e0, e1)
def hwall(v, u0, u1, t, e0=False, e1=False):
    wall([[u0, v], [u1, v]], t, e0, e1)

# --- demising / core walls ---
vwall(5.98, 0.60, 7.27, 0.20, e0=True)          # unit0 | stair1 + corridorA (entrance)
hwall(7.27, 5.98, 17.25, 0.20)         # corridorA | unit0 living + unit2
vwall(6.80, 7.07, 11.50, 0.20, e1=True)         # unit0 | unit2
vwall(8.545, 0.60, 5.77, 0.45, e0=True)         # stair1 | unit1 (covers shaft2)
hwall(5.67, 8.545, 17.25, 0.20)        # corridorA | unit1
vwall(17.45, 4.57, 8.27, 0.45)         # shaft5 wall (corridorA|B, hall jogs)
hwall(7.27, 17.65, 28.38, 0.20)        # corridorB | unit2
hwall(5.67, 17.65, 27.00, 0.20)        # corridorB | unit1
vwall(27.00, 4.57, 5.77, 0.20)         # unit1 hall end / landing edge
hwall(5.25, 27.00, 28.38, 0.20)        # landing bottom | unit1 store2
vwall(28.155, 1.60, 5.35, 0.45, e0=True)        # unit1 | stair2 (covers shaft4)
vwall(28.455, 6.72, 12.00, 0.20, e1=True)       # unit2 | unit3 demising
vwall(28.455, 6.80, 8.60, 0.45)        # covers shaft8
hwall(6.72, 28.455, 30.955, 0.20)        # unit3 bath2 | stair2
vwall(30.955, 1.60, 6.72, 0.45, e0=True)        # unit3 | stair2 (covers shaft7, entrance)

# --- unit 0 internal ---
hwall(4.02, 0.60, 2.80, 0.35, e0=True)          # covers shaft0+shaft3
hwall(4.02, 2.80, 5.98, 0.12)
vwall(4.00, 0.60, 4.02, 0.12, e0=True)          # bedroom | bath/store
hwall(2.30, 4.00, 5.98, 0.12)          # bath | store
vwall(3.00, 4.02, 7.07, 0.12)          # kitchen | hall
hwall(7.07, 0.60, 5.98, 0.12, e0=True)          # hall/kitchen | living

# --- unit 1 internal ---
hwall(4.57, 8.545, 17.00, 0.12)         # hall bottom (left of jog)
hwall(4.57, 17.90, 27.00, 0.12)        # hall bottom (right of jog)
hwall(3.27, 17.00, 17.90, 0.12)        # jog bottom
vwall(17.00, 3.27, 4.57, 0.12)         # jog left
vwall(17.90, 3.27, 4.57, 0.12)         # jog right
for u in (13.50, 16.90, 18.90, 22.20, 24.70, 26.20):
    vwall(u, 0.60, 4.57, 0.12, e0=True)
# store2 L: top wall at 4.57 for u 26.2..27 already hall bottom; right part top 5.5 = landing wall

# --- unit 2 (strip) internal ---
hwall(8.27, 6.80, 9.00, 0.12)
wall([[9.00, 8.27], [10.50, 8.27]], 0.0)   # open living|hall
hwall(8.27, 10.50, 17.00, 0.12)
hwall(8.27, 17.90, 28.23, 0.12)
hwall(9.57, 17.00, 17.90, 0.12)        # jog top
vwall(17.00, 8.27, 9.57, 0.12)
vwall(17.90, 8.27, 9.57, 0.12)
for u in (11.30, 14.30, 18.90, 21.80, 24.20, 27.00):
    vwall(u, 8.27, 12.00, 0.12, e1=True)
vwall(17.00, 9.57, 12.00, 0.12, e1=True)

# --- unit 3 (top wrap) internal ---
hwall(5.70, 31.18, 39.50, 0.12, e1=True)        # hall bottom
hwall(7.20, 31.18, 39.50, 0.12, e1=True)        # hall top
for u in (34.30, 37.40, 39.00):
    vwall(u, 1.60, 5.70, 0.12, e0=True)
for u in (34.80, 37.30):
    vwall(u, 7.20, 12.00, 0.12, e1=True)
vwall(31.18, 6.60, 9.00, 0.12)         # bath2 | hall/living
hwall(9.00, 28.455, 31.18, 0.12)        # bath2 | living extension
hwall(11.00, 37.30, 39.50, 0.12, e1=True)  # unit3 kitchen | storeroom

# extend facade-meeting ends
def fix_walls():
    res = []
    for path, t, e0, e1 in W:
        p = [list(map(float, q)) for q in path]
        if len(p) == 2:
            a, b = np.array(p[0]), np.array(p[1])
            dirv = b - a
            if np.linalg.norm(dirv) > 0:
                for idx, sgn, flag in ((0, -1, e0), (1, 1, e1)):
                    if flag:
                        dd = dirv/np.linalg.norm(dirv)*sgn
                        p[idx] = facade_end(p[idx], dd)
        res.append((p, t))
    return res

WALLS = fix_walls()

# ---------------- labels ----------------
L = []
def lab(u, v, t, unit=None):
    e = {"at": [u, v], "type": t}
    if unit is not None:
        e["unit"] = unit
    L.append(e)

# unit 0
lab(2.0, 2.0, "bedroom", 0)
lab(5.0, 3.2, "bathroom", 0)
lab(5.0, 1.2, "storeroom", 0)
lab(1.6, 5.6, "kitchen", 0)
lab(4.6, 5.6, "corridor", 0)
lab(3.0, 9.5, "living", 0)
# unit 1
lab(11.0, 2.4, "living", 1)
lab(15.2, 2.4, "bedroom", 1)
lab(18.0, 2.0, "bathroom", 1)
lab(20.5, 2.6, "bedroom", 1)
lab(23.4, 2.6, "kitchen", 1)
lab(25.4, 2.6, "storeroom", 1)
lab(27.2, 2.6, "storeroom", 1)
lab(12.0, 5.1, "corridor", 1)
# unit 2 (strip)
lab(9.0, 10.0, "living", 2)
lab(12.8, 10.0, "bedroom", 2)
lab(15.6, 10.2, "bedroom", 2)
lab(18.3, 10.6, "bathroom", 2)
lab(20.3, 10.6, "bedroom", 2)
lab(23.2, 10.6, "bedroom", 2)
lab(25.8, 10.6, "kitchen", 2)
lab(27.6, 10.6, "bathroom", 2)
lab(20.0, 7.7, "corridor", 2)
# unit 3 (top wrap)
lab(32.7, 3.4, "bedroom", 3)
lab(35.8, 3.4, "bedroom", 3)
lab(38.2, 3.4, "bathroom", 3)
lab(39.6, 3.4, "storeroom", 3)
lab(33.0, 10.0, "living", 3)
lab(36.0, 10.0, "bedroom", 3)
lab(38.7, 10.0, "kitchen", 3)
lab(38.7, 12.1, "storeroom", 3)
lab(30.0, 7.9, "bathroom", 3)
lab(36.0, 6.45, "corridor", 3)
# public corridors
lab(12.0, 6.42, "corridor")
lab(22.0, 6.42, "corridor")

# ---------------- doors ----------------
DR = []
def door(u, v, w, k):
    DR.append({"at": [u, v], "width": w, "kind": k})

# entrances
door(5.98, 6.40, 0.95, "entrance")     # unit0
door(9.50, 5.67, 0.95, "entrance")     # unit1
door(25.50, 7.27, 0.95, "entrance")    # unit2
door(30.955, 6.20, 0.95, "entrance")   # unit3
# unit0 rooms
door(3.50, 4.02, 0.85, "room")         # bedroom<-hall
door(5.00, 4.02, 0.85, "room")         # bath<-hall
door(5.00, 2.30, 0.85, "room")         # store<-bath
door(3.00, 5.60, 0.85, "room")         # kitchen<-hall
door(4.50, 7.07, 0.85, "room")         # living<-hall
# unit1 rooms
door(11.00, 4.57, 0.85, "room")        # living
door(15.20, 4.57, 0.85, "room")        # bed1
door(18.20, 4.57, 0.85, "room")        # bath1 (right of jog)
door(20.50, 4.57, 0.85, "room")        # bed2
door(23.40, 4.57, 0.85, "room")        # kitchen
door(25.40, 4.57, 0.85, "room")        # store1
door(27.00, 5.00, 0.85, "room")        # store2 <- hall end
# unit2 rooms
door(7.20, 8.27, 0.85, "room")         # living
door(12.80, 8.27, 0.85, "room")        # bed1
door(15.60, 8.27, 0.85, "room")        # bed2
door(18.40, 8.27, 0.85, "room")        # bath1
door(20.30, 8.27, 0.85, "room")        # bed3
door(23.20, 8.27, 0.85, "room")        # bed4
door(25.80, 8.27, 0.85, "room")        # kitchen
door(27.60, 8.27, 0.85, "room")        # bath2
# unit3 rooms
door(32.70, 5.70, 0.85, "room")        # bed1
door(35.80, 5.70, 0.85, "room")        # bed2
door(38.20, 5.70, 0.85, "room")        # bath1
door(39.60, 5.70, 0.85, "room")        # store
door(33.00, 7.20, 0.85, "room")        # living
door(36.00, 7.20, 0.85, "room")        # bed3
door(38.70, 7.20, 0.85, "room")        # kitchen
door(38.70, 11.00, 0.85, "room")       # unit3 store <- kitchen
door(30.00, 9.00, 0.85, "room")        # bath2 <- living

# ---------------- emit ----------------
out = {
    "facade": FACADE,
    "walls": [{"path": [uv2xy(p) for p in path], "thickness": t} for path, t in WALLS],
    "labels": [{"at": uv2xy(e["at"]), "type": e["type"], **({"unit": e["unit"]} if "unit" in e else {})} for e in L],
    "doors": [{"at": uv2xy(e["at"]), "width": e["width"], "kind": e["kind"]} for e in DR],
}
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('walls', len(WALLS), 'labels', len(L), 'doors', len(DR))

# ---------------- local reconstruction check ----------------
def reconstruct():
    inner = OUT_UV.buffer(-FACADE, join_style=2)
    bands = []
    for path, t in WALLS:
        ls = LineString(path)
        bands.append(ls.buffer(max(t, 0.0002)/2, cap_style=2, join_style=2))
    core_union = unary_union([g for _, g in CORES_UV])
    blocked = unary_union(bands + [core_union])
    free = inner.difference(blocked)
    polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    polys = [p for p in polys if p.area > 0.05]
    return polys, blocked, inner

polys, blocked, inner = reconstruct()
print('free components:', len(polys))
areas = {}
unlabeled = []
for p in polys:
    match = None
    for e in L:
        if p.contains(Point(e['at'])):
            match = e; break
    if match is None:
        unlabeled.append((round(p.area, 2), tuple(round(x, 2) for x in p.bounds)))
    else:
        key = (match['type'], match.get('unit'))
        areas[key] = areas.get(key, 0) + p.area
for k in sorted(areas, key=lambda x: (str(x[1]), x[0])):
    print(k, round(areas[k], 2))
print('unlabeled:', unlabeled)
net = {}
for (t, u), a in areas.items():
    if u is not None and t != 'balcony':
        net[u] = net.get(u, 0) + a
print('NET AREAS:', {u: round(a, 1) for u, a in sorted(net.items())})
targets = {0: 70, 1: 88, 2: 110, 3: 107}
for u, a in net.items():
    t = targets[u]
    print(f'unit {u}: {a:.1f} target {t} dev {100*(a-t)/t:+.1f}%')
cov = unary_union([inner.buffer(0)] + [g for _, g in CORES_UV]).area
print('coverage approx (inner+cores+wallband within outline):')
wall_in = unary_union([b for b in blocked.geoms] if blocked.geom_type=='MultiPolygon' else [blocked]).intersection(OUT_UV)
facade_band = OUT_UV.difference(inner)
covered = unary_union([p for p in polys] + [wall_in, facade_band]).area
print('covered', round(covered, 1), 'of', round(OUT_UV.area, 1), '=', round(100*covered/OUT_UV.area, 2), '%')
