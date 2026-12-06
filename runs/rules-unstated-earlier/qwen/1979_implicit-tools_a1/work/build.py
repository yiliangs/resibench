import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as BOX
from shapely.ops import unary_union, split
from geom import DATA, OUT, OUT_AB, CORES_AB, toAB, toXY, r2

FAC = 0.3
OFF = OUT_AB.buffer(-FAC/2, join_style=2)   # facade centreline polygon
INNER = OUT_AB.buffer(-FAC, join_style=2)

def seg(a0, b0, a1, b1, t, clip=(False, False)):
    """wall in AB coords; clip flags extend the end and cut it on the facade centreline"""
    p0 = np.array([a0, b0], float); p1 = np.array([a1, b1], float)
    d = p1 - p0; L = np.linalg.norm(d); d = d / L
    if clip[0]: p0 = p0 - d * 1.0
    if clip[1]: p1 = p1 + d * 1.0
    ln = LineString([p0, p1])
    if clip[0] or clip[1]:
        ln = ln.intersection(OFF)
        if ln.is_empty: raise RuntimeError('empty wall')
        if ln.geom_type == 'MultiLineString':
            ln = max(ln.geoms, key=lambda g: g.length)
        c = list(ln.coords)
        p0 = np.array(c[0]); p1 = np.array(c[-1])
    return {'ab': [p0, p1], 't': t}

W = []
def add(*a, **k): W.append(seg(*a, **k))

# ---- public / demising ----
T0 = 0.20   # unit 0 partitions
T1 = 0.20   # unit 1 partitions
add(11.0, 0.0, 11.0, 5.75, 0.20, (True, False))    # D1 unit0 | unit1+corridor
add(12.32, 5.75, 12.32, 11.2, 0.30, (False, True)) # D2 unit0 bed2 | staircase
add(4.6, 5.75, 17.2, 5.75, 0.16)                   # D3 north side of hall/corridor
add(11.0, 4.00, 17.2, 4.00, 0.10)                  # D4 corridor south
add(17.2, 4.00, 17.2, 5.75, 0.20)                  # D5 corridor east end
add(15.26, 5.75, 15.26, 11.2, 0.20, (False, True)) # D6 staircase | unit1 bath2
# ---- unit 0 ----
add(0.0, 3.2, 4.6, 3.2, 0.0, (True, False))        # kitchen | living (open)
add(4.6, 0.0, 4.6, 3.2, 0.0, (True, False))        # kitchen | living (open)
add(4.6, 4.3, 4.6, 5.75, T0)                       # living | hall
add(4.6, 5.75, 4.6, 11.2, T0, (False, True))       # living | bed1
add(4.6, 4.3, 11.0, 4.3, T0)                       # hall south
add(8.0, 5.75, 8.0, 9.61, T0)                      # bed1 | bed2
add(2.3, 7.8, 2.3, 10.16, T0)                      # living | guest WC
add(0.0, 7.8, 2.3, 7.8, T0, (True, False))         # living | guest WC
add(7.4, 1.5, 7.4, 4.3, T0)                        # living | WC
add(9.25, 1.5, 9.25, 4.3, T0)                      # WC | store
# ---- unit 1 ----
add(15.7, 0.0, 15.7, 4.00, T1, (True, False))      # bed3 | entrance hall
add(17.0, 5.75, 17.0, 12.7, T1, (False, True))     # bath2 | hall/storeroom
add(18.56, 2.8, 18.56, 6.0, T1, (True, False))     # entrance hall/connector | bed1
add(18.56, 6.0, 25.0, 6.0, T1)                     # hall south
add(25.0, 6.0, 25.0, 7.5, T1)                      # hall east end
add(17.0, 7.5, 27.7, 7.5, T1, (False, True))       # hall north / living | bed2
add(22.3, 1.0, 22.3, 6.0, T1, (True, False))       # bed1 | living
add(18.6, 7.5, 18.6, 11.14, T1)                    # storeroom | bath1
add(20.6, 7.5, 20.6, 12.7, T1, (False, True))      # bath1 | kitchen
add(23.5, 7.5, 23.5, 12.7, T1, (False, True))      # kitchen | bed2

# ---- core walls: band centred on the core face (wall between unit and core) ----
CORE_T = [0.20, 0.20, 0.20, 0.10, 0.20, 0.20, 0.20, 0.20, 0.0]
for core, t in zip(CORES_AB, CORE_T):
    if t == 0: continue
    c = list(core.exterior.coords)
    W.append({'ring': [np.array(p) for p in c], 't': t})

def wall_poly(w):
    if 'ring' in w:
        return LineString(w['ring']).buffer(w['t']/2, join_style=2, cap_style=2)
    return LineString(w['ab']).buffer(w['t']/2, join_style=2, cap_style=2)

def build_json():
    walls = []
    for w in W:
        pts = w['ring'] if 'ring' in w else w['ab']
        walls.append({'path': [r2(toXY(p)) for p in pts], 'thickness': w['t']})
    return walls

def spaces():
    from shapely.ops import polygonize
    solid = unary_union([wall_poly(w) for w in W] + CORES_AB)
    open_region = INNER.difference(solid)
    zero = [LineString(w['ab']) for w in W if w['t'] == 0]
    lines = [open_region.boundary] + zero
    faces = list(polygonize(unary_union(lines)))
    return [f for f in faces if f.area > 1e-4 and open_region.contains(f.representative_point())]

LABELS = [
    ((2.5, 7.0), 'living', 0),
    ((3.2, 2.0), 'kitchen', 0),
    ((8.0, 5.1), 'corridor', 0),
    ((6.0, 8.0), 'bedroom', 0),
    ((1.2, 9.0), 'bathroom', 0),
    ((9.3, 7.0), 'bedroom', 0),
    ((8.3, 3.0), 'bathroom', 0),
    ((10.1, 2.5), 'storeroom', 0),
    ((14.0, 5.05), 'corridor', None),
    ((13.5, 2.3), 'bedroom', 1),
    ((20.0, 6.75), 'corridor', 1),
    ((16.1, 8.0), 'bathroom', 1),
    ((17.8, 10.0), 'storeroom', 1),
    ((19.6, 9.0), 'bathroom', 1),
    ((22.0, 10.0), 'kitchen', 1),
    ((25.5, 10.0), 'bedroom', 1),
    ((20.8, 4.5), 'bedroom', 1),
    ((25.5, 4.0), 'living', 1),
]

DOORS = [
    ((11.0, 5.0), 1.0, 'entrance'),
    ((16.45, 4.00), 1.0, 'entrance'),
    ((13.8, 5.75), 1.1, 'room'),   # corridor -> staircase
    ((4.6, 5.0), 0.9, 'room'),
    ((6.3, 5.75), 0.85, 'room'),
    ((1.3, 7.8), 0.8, 'room'),
    ((10.3, 5.75), 0.85, 'room'),
    ((8.3, 4.3), 0.8, 'room'),
    ((10.1, 4.3), 0.8, 'room'),
    ((15.7, 2.3), 0.85, 'room'),
    ((17.0, 6.75), 0.8, 'room'),
    ((17.8, 7.5), 0.8, 'room'),
    ((19.6, 7.5), 0.8, 'room'),
    ((22.0, 7.5), 0.9, 'room'),
    ((24.2, 7.5), 0.85, 'room'),
    ((20.8, 6.0), 0.85, 'room'),
    ((23.5, 6.0), 0.9, 'room'),
]

def emit(path):
    obj = {'facade': FAC,
           'walls': build_json(),
           'labels': [({'at': r2(toXY(at)), 'type': t} if u is None else
                       {'at': r2(toXY(at)), 'type': t, 'unit': u}) for at, t, u in LABELS],
           'doors': [{'at': r2(toXY(at)), 'width': w, 'kind': k} for at, w, k in DOORS]}
    j = lambda o: json.dumps(o, separators=(', ', ': '))
    txt = '{\n "facade": %s,\n "walls": [\n%s\n ],\n "labels": [\n%s\n ],\n "doors": [\n%s\n ]\n}\n' % (
        j(obj['facade']),
        ',\n'.join('  ' + j(w) for w in obj['walls']),
        ',\n'.join('  ' + l for l in map(j, obj['labels'])),
        ',\n'.join('  ' + d for d in map(j, obj['doors'])))
    open(path, 'w').write(txt)
    assert json.loads(txt) == obj
    return obj

if __name__ == '__main__':
    emit('/home/agent/work/layout.json')
    polys = spaces()
    print('n spaces', len(polys), 'total open area %.2f' % sum(p.area for p in polys))
    tot = {}
    used = []
    for at, typ, unit in LABELS:
        pt = Point(at)
        hit = [i for i, p in enumerate(polys) if p.contains(pt)]
        if len(hit) != 1:
            print('LABEL PROBLEM', at, typ, unit, hit); continue
        i = hit[0]; used.append(i)
        a = polys[i].area
        print('%-10s u%s  %7.2f   at %s' % (typ, unit, a, at))
        if unit is not None: tot[unit] = tot.get(unit, 0) + a
    print('unit totals', {k: round(v, 2) for k, v in tot.items()})
    for i, p in enumerate(polys):
        if i not in used:
            print('UNUSED %.3f  centroid %s  bounds %s' % (p.area, tuple(round(x,2) for x in p.centroid.coords[0]), tuple(round(x,2) for x in p.bounds)))
