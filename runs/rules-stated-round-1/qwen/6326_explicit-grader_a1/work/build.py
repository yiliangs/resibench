import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString, Point
from shapely.ops import unary_union, split
from frame import T, inv, data

F = 0.30  # facade

W = []   # (path, thickness)
L = []   # (at, type, unit)
D = []   # (at, width, kind)

def wall(path, th):
    W.append((path, th))

def lab(at, typ, unit=None):
    L.append((at, typ, unit))

def door(at, w, kind):
    D.append((at, w, kind))

# ---------------- core cluster walls ----------------
# S1 + E1
wall([[10.68, -1.15], [10.68, 4.65]], 0.20)
wall([[13.41, -1.15], [13.41, 10.95]], 0.20)
wall([[10.68, 4.555], [13.51, 4.555]], 0.19)
wall([[11.025, 4.55], [11.025, 6.61]], 0.45)
wall([[13.085, 4.55], [13.085, 6.61]], 0.45)
wall([[8.54, 6.61], [13.51, 6.61]], 0.20)
# S2 + E2
wall([[33.09, -1.15], [33.09, 10.95]], 0.20)
wall([[35.80, -1.15], [35.80, 6.74]], 0.20)
wall([[33.09, 4.565], [35.90, 4.565]], 0.19)
wall([[33.435, 4.56], [33.435, 6.64]], 0.45)
wall([[35.455, 4.56], [35.455, 6.64]], 0.45)
wall([[33.09, 6.64], [37.42, 6.64]], 0.20)
# S3
wall([[42.60, -1.15], [42.60, 10.95]], 0.20)
wall([[45.29, -1.15], [45.29, 4.79]], 0.20)
wall([[42.60, 4.69], [45.39, 4.69]], 0.20)
# unit 3 / unit 4 divider
wall([[23.50, -1.15], [23.50, 10.95]], 0.20)

# ---------------- unit 0 ----------------
wall([[3.70, 3.14], [10.78, 3.14]], 0.12)
wall([[7.16, -1.15], [7.16, 3.20]], 0.12)
wall([[3.70, 4.86], [11.10, 4.86]], 0.12)
wall([[8.54, 4.86], [8.54, 6.71]], 0.12)
wall([[10.00, 6.65], [10.00, 10.95]], 0.12)
lab([5.5, 1.0], 'bedroom', 0)
lab([8.9, 1.0], 'bedroom', 0)
lab([6.0, 4.0], 'corridor', 0)
lab([9.7, 5.7], 'bathroom', 0)
lab([6.0, 8.0], 'living', 0)
lab([11.6, 8.7], 'kitchen', 0)
door([10.68, 3.95], 1.0, 'entrance')
door([5.5, 3.14], 0.9, 'room')
door([8.9, 3.14], 0.9, 'room')
door([9.7, 4.86], 0.8, 'room')
door([5.5, 4.86], 0.9, 'room')
door([10.00, 8.7], 0.9, 'room')

# ---------------- unit 1 ----------------
wall([[47.26, -1.15], [47.26, 4.85]], 0.12)
wall([[45.29, 1.44], [47.32, 1.44]], 0.12)
wall([[45.29, 4.79], [51.35, 4.79]], 0.12)
wall([[45.29, 4.65], [45.29, 10.95]], 0.0)
lab([49.2, 2.0], 'bedroom', 1)
lab([46.3, 0.2], 'bathroom', 1)
lab([46.3, 3.2], 'corridor', 1)
lab([48.2, 7.8], 'living', 1)
lab([44.0, 7.8], 'kitchen', 1)
door([45.29, 3.20], 1.0, 'entrance')
door([47.26, 3.5], 0.9, 'room')
door([46.3, 1.44], 0.8, 'room')
door([46.3, 4.79], 0.9, 'room')

# ---------------- unit 2 ----------------
wall([[35.80, 3.14], [42.60, 3.14]], 0.12)
wall([[39.06, -1.15], [39.06, 3.20]], 0.12)
wall([[35.80, 4.86], [42.60, 4.86]], 0.12)
wall([[37.36, 4.86], [37.36, 10.95]], 0.12)
wall([[40.96, 3.14], [40.96, 4.86]], 0.12)
lab([37.4, 1.0], 'bedroom', 2)
lab([40.8, 1.0], 'bedroom', 2)
lab([38.5, 4.0], 'corridor', 2)
lab([36.6, 5.7], 'bathroom', 2)
lab([40.2, 8.0], 'living', 2)
lab([35.0, 8.7], 'kitchen', 2)
lab([41.7, 4.0], 'storeroom', 2)
door([35.80, 3.95], 1.0, 'entrance')
door([37.4, 3.14], 0.9, 'room')
door([40.4, 3.14], 0.9, 'room')
door([36.6, 4.86], 0.8, 'room')
door([39.5, 4.86], 0.9, 'room')
door([40.96, 4.0], 0.8, 'room')
door([37.36, 8.7], 0.9, 'room')

# ---------------- unit 3 ----------------
wall([[13.41, 3.14], [23.50, 3.14]], 0.12)
wall([[16.76, -1.15], [16.76, 3.20]], 0.12)
wall([[19.97, -1.15], [19.97, 3.20]], 0.12)
wall([[13.41, 4.86], [23.50, 4.86]], 0.12)
wall([[21.06, 3.14], [21.06, 4.86]], 0.12)
wall([[13.41, 6.94], [17.54, 6.94]], 0.12)
wall([[17.54, 4.86], [17.54, 10.95]], 0.12)
lab([15.1, 1.0], 'bedroom', 3)
lab([18.3, 1.0], 'bedroom', 3)
lab([21.7, 1.0], 'bedroom', 3)
lab([17.0, 4.0], 'corridor', 3)
lab([22.2, 4.0], 'bathroom', 3)
lab([15.5, 5.9], 'bathroom', 3)
lab([15.5, 8.8], 'kitchen', 3)
lab([20.5, 8.0], 'living', 3)
door([13.41, 3.95], 1.0, 'entrance')
door([15.1, 3.14], 0.9, 'room')
door([18.3, 3.14], 0.9, 'room')
door([20.5, 3.14], 0.9, 'room')
door([21.06, 4.0], 0.8, 'room')
door([15.5, 4.86], 0.8, 'room')
door([20.0, 4.86], 0.9, 'room')
door([17.54, 8.8], 0.9, 'room')

# ---------------- unit 4 ----------------
wall([[23.50, 3.14], [33.09, 3.14]], 0.12)
wall([[26.71, -1.15], [26.71, 3.20]], 0.12)
wall([[29.88, -1.15], [29.88, 3.20]], 0.12)
wall([[23.50, 4.86], [33.09, 4.86]], 0.12)
wall([[25.44, 3.14], [25.44, 4.86]], 0.12)
wall([[29.46, 6.94], [33.09, 6.94]], 0.12)
wall([[29.46, 4.86], [29.46, 10.95]], 0.12)
lab([25.1, 1.0], 'bedroom', 4)
lab([28.3, 1.0], 'bedroom', 4)
lab([31.4, 1.0], 'bedroom', 4)
lab([29.0, 4.0], 'corridor', 4)
lab([24.5, 4.0], 'bathroom', 4)
lab([31.2, 5.9], 'bathroom', 4)
lab([31.2, 8.8], 'kitchen', 4)
lab([26.5, 8.0], 'living', 4)
door([33.09, 3.95], 1.0, 'entrance')
door([26.1, 3.14], 0.9, 'room')
door([28.3, 3.14], 0.9, 'room')
door([31.4, 3.14], 0.9, 'room')
door([25.44, 4.0], 0.8, 'room')
door([31.2, 4.86], 0.8, 'room')
door([26.5, 4.86], 0.9, 'room')
door([29.46, 8.8], 0.9, 'room')

# ---------------- emit ----------------
out = {
    'facade': F,
    'walls': [{'path': [inv(p) for p in path], 'thickness': th} for path, th in W],
    'labels': [{'at': inv(a), 'type': t, **({'unit': u} if u is not None else {})} for a, t, u in L],
    'doors': [{'at': inv(a), 'width': w, 'kind': k} for a, w, k in D],
}
json.dump(out, open('/home/agent/work/layout.json', 'w'), indent=1)

# ---------------- local converter model ----------------
O = Polygon(data['outline'])
band = O.difference(O.buffer(-F, join_style=2))
wpos = unary_union([LineString([inv(p) for p in path]).buffer(th / 2, cap_style=2, join_style=2)
                    for path, th in W if th > 0])
wzero = MultiLineString([[inv(p) for p in path] for path, th in W if th == 0])
cores = unary_union([Polygon(c['polygon']) for c in data['cores']])
free = O.difference(band).difference(wpos).difference(cores)
parts = list(free.geoms if free.geom_type == 'MultiPolygon' else [free])
for path, th in W:
    if th != 0:
        continue
    ln = LineString([inv(p) for p in path])
    nxt = []
    for g in parts:
        nxt.extend(list(split(g, ln).geoms))
    parts = nxt
parts = [p for p in parts if p.area > 1e-6]

prog = {p['unit_index']: p for p in data['programme']}
nets = {i: 0.0 for i in prog}
rooms = {i: [] for i in prog}
unl = []
for p in parts:
    hit = None
    for a, t, u in L:
        if p.covers(Point(inv(a))):
            hit = (t, u)
            break
    if hit is None:
        unl.append(p)
        continue
    t, u = hit
    if u is not None:
        nets[u] += p.area
        rooms[u].append((t, round(p.area, 2)))
    print(f'{str(u):>4} {t:<10} {p.area:7.2f}')
print('--- unlabeled ---')
for p in unl:
    print(round(p.area, 3), p.centroid.x, p.centroid.y)
print('unused total', round(sum(p.area for p in unl), 3))
print('--- nets ---')
for i in sorted(prog):
    tgt = prog[i]['net_area']
    print(i, round(nets[i], 2), 'target', tgt, 'dev', round(100 * (nets[i] / tgt - 1), 1), '%',
          sorted(rooms[i]))
covered = O.area - sum(p.area for p in unl)
print('coverage', round(100 * covered / O.area, 2), '%')
