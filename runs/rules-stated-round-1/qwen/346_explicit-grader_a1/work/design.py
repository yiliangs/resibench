import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geom import OUT, CORE, to_local, to_global, DATA

FAC = 0.35
INTER = OUT.buffer(-FAC, join_style=2)

walls = []
labels = []
doors = []

def W(path, t): walls.append((path, t))
def L(p, ty, u=None): labels.append((p, ty, u))
def D(p, w, k): doors.append((p, w, k))

Dx = 14.7
CLx, CRx, CBY, CTY = 13.25, 15.66, 4.15, 8.98
LOG = -0.6   # loggia top edge (unit1)

# demising + core
W([(Dx, -2.7), (Dx, CBY)], 0.25)
CLw, CRw = 13.20, 15.735
W([(CLw, CBY-0.15), (CLw, CTY+0.3)], 0.15)
W([(CRw, CBY-0.15), (CRw, CTY+0.3)], 0.15)
W([(CLx-0.1, CBY), (CRx+0.1, CBY)], 0.15)

# ---- UNIT 0 ----
W([(10.4, 0.9), (10.4, 9.1)], 0.12)
W([(10.4, 7.0), (13.33, 7.0)], 0.12)
W([(10.4, 4.3), (13.33, 4.3)], 0.12)
W([(5.7, 0.9), (Dx+0.13, 0.9)], 0.12)
W([(9.42, -2.7), (9.42, 0.9)], 0.12)
W([(10.4, 2.7), (Dx+0.13, 2.7)], 0.12)

# ---- UNIT 1 ----
W([(15.58, 4.3), (23.2, 4.3)], 0.12)
W([(18.0, 4.3), (18.0, 9.1)], 0.12)
W([(18.0, LOG), (18.0, 4.3)], 0.12)
W([(Dx, 1.5), (18.0, 1.5)], 0.12)
W([(20.1, -3.2), (20.1, 4.3)], 0.12)
W([(Dx, LOG), (20.1, LOG)], 0.12)   # loggia separation

def build():
    bands = [LineString(p).buffer(t/2.0, cap_style=2, join_style=2) for p, t in walls if t > 0]
    solid = unary_union(bands)
    free = INTER.difference(CORE).difference(solid)
    polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    return [p for p in polys if p.area > 0.05], solid

# labels (local)
L((8.0, 5.0), 'living', 0)
L((7.6, -1.2), 'bedroom', 0)
L((11.9, -0.8), 'bedroom', 0)
L((11.8, 5.6), 'corridor', 0)
L((11.8, 8.0), 'kitchen', 0)
L((12.5, 1.8), 'bathroom', 0)
L((12.5, 3.5), 'storeroom', 0)
L((16.8, 6.5), 'corridor', 1)
L((20.5, 6.5), 'living', 1)
L((21.3, 1.0), 'bedroom', 1)
L((16.3, 0.3), 'kitchen', 1)
L((16.3, 2.9), 'bathroom', 1)
L((18.8, 2.0), 'corridor', 1)
L((17.0, -1.5), 'balcony', 1)

# doors (local)
D((13.20, 6.0), 1.0, 'entrance')
D((10.4, 5.5), 0.9, 'room')
D((11.8, 7.0), 0.9, 'room')
D((7.5, 0.9), 0.9, 'room')
D((9.9, 0.9), 0.9, 'room')
D((10.4, 1.8), 0.8, 'room')
D((10.4, 3.5), 0.8, 'room')
D((15.735, 6.0), 1.0, 'entrance')
D((18.0, 6.5), 0.9, 'room')
D((18.8, 4.3), 0.9, 'room')
D((20.1, 2.0), 0.9, 'room')
D((18.0, 0.3), 0.9, 'room')
D((18.0, 2.8), 0.8, 'room')
D((16.5, LOG), 0.9, 'room')

def r2(p):
    g = to_global(p)
    return [round(g[0], 2), round(g[1], 2)]

def emit():
    out = {"facade": FAC,
           "walls": [{"path": [r2(p) for p in path], "thickness": t} for path, t in walls],
           "labels": [{"at": r2(p), "type": ty, **({"unit": u} if u is not None else {})} for p, ty, u in labels],
           "doors": [{"at": r2(p), "width": w, "kind": k} for p, w, k in doors]}
    json.dump(out, open('/home/agent/work/layout.json', 'w'))
    return out

if __name__ == '__main__':
    polys, solid = build()
    print("num spaces", len(polys), "wall area", round(solid.intersection(INTER).area, 2))
    # assign labels to components
    net = {0: 0.0, 1: 0.0}
    for p, ty, u in labels:
        comp = [q for q in polys if q.contains(Point(p))]
        if not comp:
            print("LABEL NOT IN SPACE", p, ty, u); continue
        a = comp[0].area
        print(f"{ty:10s} u{u}  area {a:6.2f}")
        if u is not None and ty != 'balcony':
            net[u] += a
    print("NET", {k: round(v, 2) for k, v in net.items()})
    emit()
