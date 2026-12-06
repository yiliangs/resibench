import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
sys.path.insert(0, '/home/agent/work')
from convert import convert, report

DATA = json.load(open('/home/agent/work/input.json'))
th, mx, my = np.load('/home/agent/work/frame.npy')
R = np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])
Rinv = R.T
OFF = np.array([mx, my])
OUT_UV = Polygon([R @ np.array(p) - OFF for p in DATA['outline']])

def to_xy(p):
    q = Rinv @ (np.array(p) + OFF)
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

def clip(path):
    ls = LineString(path)
    inter = ls.intersection(OUT_UV)
    if inter.is_empty:
        return path
    if inter.geom_type == 'LineString':
        return [list(c) for c in inter.coords]
    if inter.geom_type == 'MultiLineString':
        best = max(inter.geoms, key=lambda g: g.length)
        return [list(c) for c in best.coords]
    return path

WALLS = []
LABELS = []
DOORS = []

def W(path, t=0.1, do_clip=True):
    p = clip(path) if do_clip else path
    WALLS.append({'path': [to_xy(q) for q in p], 'thickness': t, '_uv': p})

def L(u, v, typ, unit=None):
    d = {'at': to_xy([u, v]), 'type': typ, '_uv': [u, v]}
    if unit is not None:
        d['unit'] = unit
    LABELS.append(d)

def D(u, v, w=0.8, kind='room'):
    DOORS.append({'at': to_xy([u, v]), 'width': w, 'kind': kind, '_uv': [u, v]})

# ---------------- global ----------------
FAC = 0.30
# core enclosure ring (public corridor inside)
W([[7.40, 9.60], [11.70, 9.60], [11.70, 21.60], [7.40, 21.60], [7.40, 9.60]], 0.2, do_clip=False)
# demising west/east units
W([[9.50, 0.5], [9.50, 9.60]], 0.2)
W([[9.50, 21.60], [9.50, 29.8]], 0.2)
# demising south/north units
W([[1.0, 16.30], [7.40, 16.30]], 0.2)
W([[11.70, 16.30], [18.5, 16.30]], 0.2)
L(9.5, 12.2, 'corridor')

# ---------------- unit 0 (SW, 4.5) ----------------
W([[5.85, -0.5], [5.85, 13.35]], 0.2)         # living/kitchen | hall
W([[1.0, 5.85], [5.85, 5.85]], 0.2)           # living | bed3
W([[1.0, 9.55], [5.85, 9.55]], 0.2)           # bed3 | bed2
W([[1.0, 13.35], [7.40, 13.35]], 0.2)         # bed2/hall | bed1
W([[5.85, 4.35], [9.50, 4.35]], 0.2)          # kitchen | hall/store
W([[7.40, 4.35], [7.40, 9.60]], 0.2)          # hall | baths
W([[7.40, 7.17], [9.50, 7.17]], 0.2)          # bath1 | bath2
W([[7.40, 5.75], [9.50, 5.75]], 0.2)          # bath2 | store
W([[2.33, 6.51], [2.76, 6.51], [2.76, 6.58], [2.33, 6.58], [2.33, 6.51]], 0.30, do_clip=False)  # shaft boxing
L(3.4, 3.0, 'living', 0)
L(7.6, 2.9, 'kitchen', 0)
L(4.0, 14.8, 'bedroom', 0)
L(4.0, 11.4, 'bedroom', 0)
L(4.0, 7.6, 'bedroom', 0)
L(6.6, 10.5, 'corridor', 0)
L(8.4, 8.3, 'bathroom', 0)
L(8.4, 6.4, 'bathroom', 0)
L(8.4, 5.0, 'storeroom', 0)
D(7.40, 11.80, 1.0, 'entrance')
D(5.85, 5.00, 0.9)      # living
D(6.60, 4.35, 0.9)      # kitchen
D(6.60, 13.35, 0.9)     # bed1
D(5.85, 11.50, 0.9)     # bed2
D(5.85, 8.00, 0.9)      # bed3
D(7.40, 8.30, 0.8)      # bath1
D(7.40, 6.40, 0.8)      # bath2
D(7.40, 5.00, 0.8)      # store

# ---------------- unit 1 (SE, 4.5) ----------------
W([[13.25, 1.0], [13.25, 13.35]], 0.2)
W([[13.25, 5.85], [18.0, 5.85]], 0.2)
W([[13.25, 9.55], [18.0, 9.55]], 0.2)
W([[11.70, 13.35], [18.0, 13.35]], 0.2)
W([[9.50, 4.35], [13.25, 4.35]], 0.2)
W([[11.70, 4.35], [11.70, 9.60]], 0.2)
W([[9.50, 7.17], [11.70, 7.17]], 0.2)
W([[9.50, 5.75], [11.70, 5.75]], 0.2)
L(15.4, 3.0, 'living', 1)
L(11.3, 2.9, 'kitchen', 1)
L(14.0, 14.8, 'bedroom', 1)
L(15.0, 11.4, 'bedroom', 1)
L(15.0, 7.6, 'bedroom', 1)
L(12.5, 10.5, 'corridor', 1)
L(10.6, 8.3, 'bathroom', 1)
L(10.6, 6.4, 'bathroom', 1)
L(10.6, 5.0, 'storeroom', 1)
D(11.70, 11.80, 1.0, 'entrance')
D(13.25, 5.00, 0.9)
D(12.50, 4.35, 0.9)
D(12.50, 13.35, 0.9)
D(13.25, 11.50, 0.9)
D(13.25, 8.00, 0.9)
D(11.70, 8.30, 0.8)
D(11.70, 6.40, 0.8)
D(11.70, 5.00, 0.8)

# ---------------- unit 2 (NW, 3.5) ----------------
W([[5.85, 16.30], [5.85, 29.8]], 0.2)
W([[7.40, 21.60], [7.40, 24.95]], 0.2)
W([[1.0, 20.05], [5.85, 20.05]], 0.2)
W([[1.0, 21.65], [5.85, 21.65]], 0.2)
W([[1.0, 23.85], [5.85, 23.85]], 0.2)
W([[4.05, 21.65], [4.05, 23.85]], 0.2)
W([[5.85, 24.95], [9.50, 24.95]], 0.2)
L(3.4, 26.5, 'living', 2)
L(7.6, 27.0, 'bedroom', 2)
L(4.0, 18.0, 'bedroom', 2)
L(8.4, 23.3, 'kitchen', 2)
L(6.6, 22.0, 'corridor', 2)
L(4.0, 20.9, 'bathroom', 2)
L(3.1, 22.7, 'bathroom', 2)
L(4.9, 22.7, 'storeroom', 2)
D(7.40, 19.60, 1.0, 'entrance')
D(5.85, 17.00, 0.9)
D(5.85, 21.00, 0.8)
D(5.85, 22.70, 0.8)
D(3.10, 23.85, 0.8)
D(5.85, 24.40, 0.9)
D(6.60, 24.95, 0.9)
D(7.40, 23.50, 0.9)

# ---------------- unit 3 (NE, 3.5) ----------------
W([[13.25, 16.30], [13.25, 29.8]], 0.2)
W([[11.70, 21.60], [11.70, 24.95]], 0.2)
W([[13.25, 20.05], [18.0, 20.05]], 0.2)
W([[13.25, 21.65], [18.0, 21.65]], 0.2)
W([[13.25, 23.85], [18.0, 23.85]], 0.2)
W([[14.85, 21.65], [14.85, 23.85]], 0.2)
W([[9.50, 24.95], [13.25, 24.95]], 0.2)
L(15.4, 26.5, 'living', 3)
L(11.3, 27.0, 'bedroom', 3)
L(15.0, 18.0, 'bedroom', 3)
L(10.6, 23.3, 'kitchen', 3)
L(12.5, 22.0, 'corridor', 3)
L(15.0, 20.9, 'bathroom', 3)
L(15.8, 22.7, 'bathroom', 3)
L(14.0, 22.7, 'storeroom', 3)
D(11.70, 19.60, 1.0, 'entrance')
D(13.25, 17.00, 0.9)
D(13.25, 21.00, 0.8)
D(13.25, 22.70, 0.8)
D(15.80, 23.85, 0.8)
D(13.25, 24.40, 0.9)
D(12.50, 24.95, 0.9)
D(11.70, 23.50, 0.9)

layout = {'facade': FAC,
          'walls': [{'path': w['path'], 'thickness': w['thickness']} for w in WALLS],
          'labels': [{k: v for k, v in l.items() if k != '_uv'} for l in LABELS],
          'doors': [{k: v for k, v in d.items() if k != '_uv'} for d in DOORS]}

if __name__ == '__main__':
    json.dump(layout, open('/home/agent/work/layout.json', 'w'))
    rooms, unused = report(DATA['outline'], DATA['cores'], layout)
    nets = {}
    for r in rooms:
        u = r['label'].get('unit')
        if u is not None:
            nets[u] = nets.get(u, 0) + r['area']
    print('nets', {k: round(v, 2) for k, v in sorted(nets.items())})
    print('targets', [p['net_area'] for p in DATA['programme']])
    corr = sum(r['area'] for r in rooms if r['label'].get('unit') is None)
    print('public corridor %.2f (%.2f%%)' % (corr, 100*corr/DATA['plate_area']))
