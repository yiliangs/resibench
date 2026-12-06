import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union, split, polygonize
from shapely import affinity

d = np.array([3.11, 8.39]); d = d/np.linalg.norm(d)
v = d
u = np.array([d[1], -d[0]])
R = np.array([u, v])
OFF = np.array([2.044, -3.337])   # UV = R@xy + OFF

def to_uv(p): return R @ np.array(p) + OFF
def to_xy(p): return R.T @ (np.array(p) - OFF)

outline_xy = [[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
core_xy = [[9.49, 11.79], [11.79, 10.93], [10.22, 6.68], [7.91, 7.54]]
outline = Polygon([to_uv(p) for p in outline_xy])
core = Polygon([to_uv(p) for p in core_xy])

FACADE = 0.30
walls = []   # (path_uv, thickness)
labels = []  # (at_uv, type, unit)
doors = []   # (at_uv, width, kind)

def W(path, t): walls.append((path, t))
def L(p, ty, un=None): labels.append((p, ty, un))
def D(p, w, k): doors.append((p, w, k))

# ---------------- demising unit0 / unit1 ----------------
W([[11.10, 2.93], [11.10, 15.62]], 0.20)
# ---------------- core walls ----------------
W([[6.80, 6.36], [6.80, 11.14]], 0.16)            # core west
W([[6.72, 11.06], [11.10, 11.06]], 0.16)          # core north + corridor north
W([[3.50, 6.44], [5.50, 6.44]], 0.16)             # bath0 south
W([[6.72, 6.44], [11.10, 6.44]], 0.16)            # core south + corridor south
# ---------------- unit 0 ----------------
W([[6.80, 11.14], [6.80, 13.25]], 0.0)            # living | kitchen (open)
W([[0.00, 9.05], [5.45, 9.05]], 0.10)             # living | bed2,bath0
W([[5.45, 9.05], [6.88, 9.05]], 0.0)              # hall | living (open)
W([[3.55, 5.10], [3.55, 9.05]], 0.10)             # bed2 | bath0/hall
W([[5.45, 6.36], [5.45, 9.05]], 0.10)             # bath0 | hall arm
W([[0.00, 5.04], [11.10, 5.04]], 0.12)            # hall south
W([[2.40, 2.00], [2.40, 5.04]], 0.12)             # balcony0 | bed3
W([[5.60, 0.85], [5.60, 5.04]], 0.12)             # bed3 | bed1
W([[9.40, 2.80], [9.40, 5.04]], 0.12)             # bed1 | WC0
# ---------------- unit 1 ----------------
W([[11.10, 11.15], [15.90, 11.15]], 0.10)         # hall1 north (bed1 / living)
W([[12.65, 9.75], [15.90, 9.75]], 0.10)           # hall1 south
W([[15.90, 9.70], [15.90, 11.15]], 0.0)           # hall1 | living (open)
W([[14.70, 11.15], [14.70, 15.62]], 0.10)         # bed1 | living
W([[9.16, 13.30], [11.10, 13.30]], 0.10)          # WC1 south
W([[12.65, 7.35], [12.65, 9.75]], 0.10)           # hall arm | bath1
W([[11.10, 7.35], [14.90, 7.35]], 0.10)           # bed2/bath2 north  (kitchen south too)
W([[14.90, 7.35], [19.13, 7.35]], 0.10)           # kitchen1 south
W([[14.90, 7.35], [14.90, 9.75]], 0.10)           # bath1 | kitchen1
W([[16.90, 7.35], [16.90, 9.75]], 0.0)            # kitchen1 | living extension (open)
W([[15.90, 9.75], [16.90, 9.75]], 0.0)            # kitchen1 | living (open)
W([[14.30, 2.00], [14.30, 7.35]], 0.12)           # bed2 east | store1/bath2
W([[14.30, 4.55], [16.47, 4.55]], 0.10)           # store1 | bath2
W([[16.41, 4.00], [16.41, 7.35]], 0.12)           # bath2/store1 | loggia
# ---------------- labels ----------------
L([3.0, 11.2], 'living', 0)
L([8.9, 12.2], 'kitchen', 0)
L([1.8, 7.0], 'bedroom', 0)
L([4.4, 7.7], 'bathroom', 0)
L([8.0, 5.7], 'corridor', 0)
L([4.0, 2.6], 'bedroom', 0)
L([7.4, 3.0], 'bedroom', 0)
L([10.2, 4.1], 'bathroom', 0)
L([1.3, 3.7], 'balcony', 0)
L([10.15, 8.7], 'corridor')
L([12.9, 13.2], 'bedroom', 1)
L([16.8, 13.2], 'living', 1)
L([10.2, 14.3], 'bathroom', 1)
L([13.5, 10.45], 'corridor', 1)
L([13.7, 8.5], 'bathroom', 1)
L([15.7, 8.5], 'kitchen', 1)
L([12.5, 5.2], 'bedroom', 1)
L([15.3, 6.0], 'bathroom', 1)
L([15.3, 3.4], 'storeroom', 1)
L([17.6, 5.9], 'balcony', 1)
# ---------------- doors ----------------
D([9.90, 6.44], 1.0, 'entrance')     # unit0
D([11.10, 10.45], 1.0, 'entrance')   # unit1
D([3.55, 5.7], 0.9, 'room')          # bed2 unit0
D([4.5, 5.04], 0.9, 'room')          # bed3
D([7.5, 5.04], 0.9, 'room')          # bed1 unit0
D([9.40, 4.1], 0.9, 'room')          # WC0 en-suite bed1
D([5.45, 7.6], 0.9, 'room')          # bath0
D([1.4, 5.04], 0.9, 'room')          # balcony0 from bed2
D([2.40, 3.7], 0.9, 'room')          # balcony0 from bed3
D([12.5, 11.15], 0.9, 'room')        # bed1 unit1
D([11.10, 14.3], 0.9, 'room')        # WC1
D([15.3, 11.15], 0.9, 'room')        # living1
D([12.65, 8.5], 0.9, 'room')         # bath1
D([11.9, 7.35], 0.9, 'room')         # bed2 unit1
D([14.30, 3.9], 0.9, 'room')         # store1
D([14.30, 6.0], 0.9, 'room')         # bath2
D([17.9, 7.35], 0.9, 'room')         # loggia from living

def build():
    interior = outline.buffer(-FACADE, join_style=2, mitre_limit=10)
    bands = [core]
    zero = []
    for path, t in walls:
        ls = LineString(path)
        if t > 0:
            bands.append(ls.buffer(t/2, cap_style=2, join_style=2, mitre_limit=10))
        else:
            zero.append(ls)
    base = interior.difference(unary_union(bands))
    polys = list(base.geoms) if base.geom_type == 'MultiPolygon' else [base]
    if zero:
        rings = []
        for p in polys:
            rings.append(LineString(p.exterior.coords))
            for h in p.interiors:
                rings.append(LineString(h.coords))
        lines = unary_union(rings + zero)
        faces = list(polygonize(lines))
        out = []
        for f in faces:
            if base.contains(f.representative_point()):
                out.append(f)
        polys = out
    return [p for p in polys if p.area > 1e-6]

def report():
    polys = build()
    used = set()
    tot = {}
    print('--- spaces ---')
    for p, ty, un in labels:
        pt = Point(p)
        hit = [i for i, q in enumerate(polys) if q.contains(pt)]
        if not hit:
            print(f'LABEL {ty} u{un} at {p} -> NO SPACE')
            continue
        i = hit[0]
        if i in used: print(f'LABEL {ty} u{un} duplicate space {i}')
        used.add(i)
        a = polys[i].area
        key = (un, ty)
        tot[key] = tot.get(key, 0) + a
        print(f'{str(un):>4} {ty:<10} {a:7.2f}  bbox {tuple(round(x,2) for x in polys[i].bounds)}')
    print('--- unlabeled ---')
    un_area = 0
    for i, q in enumerate(polys):
        if i not in used:
            un_area += q.area
            print(f'  area {q.area:6.2f} bbox {tuple(round(x,2) for x in q.bounds)}')
    print('unlabeled total', round(un_area, 2))
    net0 = sum(a for (un, ty), a in tot.items() if un == 0 and ty != 'balcony')
    net1 = sum(a for (un, ty), a in tot.items() if un == 1 and ty != 'balcony')
    pub = sum(a for (un, ty), a in tot.items() if un is None)
    print('net unit0', round(net0, 2), ' net unit1', round(net1, 2), ' public corridor', round(pub, 2))
    print('outline', round(outline.area, 2), 'interior', round(outline.buffer(-FACADE, join_style=2).area, 2))

def emit():
    out = {'facade': FACADE, 'walls': [], 'labels': [], 'doors': []}
    for path, t in walls:
        out['walls'].append({'path': [[round(float(x), 2) for x in to_xy(p)] for p in path], 'thickness': t})
    for p, ty, un in labels:
        e = {'at': [round(float(x), 2) for x in to_xy(p)], 'type': ty}
        if un is not None: e['unit'] = un
        out['labels'].append(e)
    for p, w, k in doors:
        out['doors'].append({'at': [round(float(x), 2) for x in to_xy(p)], 'width': w, 'kind': k})
    json.dump(out, open('/home/agent/work/layout.json', 'w'))

if __name__ == '__main__':
    report()
    emit()
