import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geom import OUTLINE, CORES, compute
from rot import to_xy, rot_poly, ROUT, RCORES

R = []
def rect(u0, v0, u1, v1, unit, typ, open_to=None):
    R.append(dict(u0=u0, v0=v0, u1=u1, v1=v1, unit=unit, typ=typ, open_to=open_to))

# ---------------- public corridor ----------------
rect(14.2, -0.9, 41.8, 0.89, None, 'corridor')
rect(17.0, 0.89, 19.22, 3.96, None, 'corridor')
rect(19.22, 0.89, 21.5, 1.88, None, 'corridor')
rect(20.83, 1.88, 21.5, 3.96, None, 'corridor')
rect(34.6, 0.89, 35.15, 2.91, None, 'corridor')
rect(36.92, 0.89, 39.0, 4.96, None, 'corridor')

# ---------------- unit 0 : SW wrap, 3.5 ----------------
U0 = [
    (10.8, -0.9, 14.2, 0.89, 'corridor', None),
    (10.8, 0.89, 12.5, 3.4, 'corridor', None),
    (10.8, -2.9, 14.2, -0.9, 'corridor', None),
    (12.5, 0.89, 15.6, 3.4, 'dining', 'living'),
    (15.6, 0.89, 17.0, 3.4, 'bathroom', None),
    (10.8, 3.4, 15.6, 9.2, 'living', None),
    (15.6, 3.4, 17.0, 6.4, 'bathroom', None),
    (15.6, 6.4, 17.0, 9.2, 'storeroom', None),
    (10.8, 9.2, 14.2, 13.2, 'bedroom', None),
    (14.2, 9.2, 17.0, 13.2, 'kitchen', 'living'),
    (10.8, -7.2, 14.2, -2.9, 'bedroom', None),
    (8.3, -7.2, 10.8, 10.14, 'balcony', None),
    (17.0, 5.54, 18.62, 13.2, 'balcony', None),
    (18.62, 9.02, 21.5, 10.8, 'balcony', None),
]
for u0, v0, u1, v1, t, o in U0:
    rect(u0, v0, u1, v1, 0, t, o)

# ---------------- unit 1 : SE middle, 4.5 ----------------
rect(14.2, -2.6, 26.9, -0.9, 1, 'corridor')
rect(14.2, -7.2, 17.7, -2.6, 1, 'bedroom')
rect(17.7, -7.2, 21.2, -2.6, 1, 'bedroom')
rect(21.2, -7.2, 24.7, -2.6, 1, 'bedroom')
rect(24.7, -7.2, 26.5, -4.6, 1, 'bathroom')
rect(24.7, -4.6, 26.5, -2.6, 1, 'storeroom')
rect(28.5, -8.7, 34.0, -2.6, 1, 'living')
rect(26.5, -7.2, 28.5, -2.6, 1, 'kitchen', 'living')
rect(26.9, -2.6, 29.1, -0.9, 1, 'bathroom')
rect(29.1, -2.6, 31.3, -0.9, 1, 'storeroom')
rect(31.3, -2.6, 34.0, -0.9, 1, 'storeroom')
rect(34.0, -8.7, 38.0, -0.9, 1, 'balcony')

# ---------------- unit 2 : NW middle, 4.5 ----------------
rect(21.5, 0.89, 29.5, 2.6, 2, 'corridor')
rect(29.5, 0.89, 32.0, 2.6, 2, 'bathroom')
rect(32.0, 0.89, 34.6, 2.6, 2, 'storeroom')
rect(21.5, 2.6, 23.4, 5.5, 2, 'bathroom')
rect(23.4, 2.6, 24.6, 5.5, 2, 'storeroom')
rect(24.6, 2.6, 27.7, 5.5, 2, 'kitchen', 'dining')
rect(27.7, 2.6, 34.6, 5.5, 2, 'dining', 'living')
rect(21.5, 5.5, 24.6, 10.8, 2, 'bedroom')
rect(24.6, 5.5, 27.7, 10.8, 2, 'bedroom')
rect(27.7, 5.5, 34.6, 10.8, 2, 'living')
rect(34.6, 8.21, 39.0, 12.9, 2, 'bedroom')
rect(36.9, 4.96, 39.0, 8.21, 2, 'balcony')

# ---------------- unit 3 : NE wrap, 3.5 (mirror of unit 0) ----------------
for u0, v0, u1, v1, t, o in U0:
    if t == 'balcony' and u0 in (17.0, 18.62):
        continue
    a, b = 56.0 - u1, 56.0 - u0
    if t == 'balcony' and u0 == 8.3:
        a, b = 45.5, 48.4
    elif b == 45.2:
        b = 45.5
    rect(a, v0, b, v1, 3, t, o)
rect(38.0, -8.7, 41.8, -0.9, 3, 'balcony')

# ---------------------------------------------------------------- walls
def edges(r):
    u0, v0, u1, v1 = r['u0'], r['v0'], r['u1'], r['v1']
    return [('H', v0, u0, u1), ('H', v1, u0, u1), ('V', u0, v0, v1), ('V', u1, v0, v1)]

def overlap(a0, a1, b0, b1):
    lo, hi = max(a0, b0), min(a1, b1)
    return (lo, hi) if hi - lo > 0.05 else None

walls = []
seen = set()
for i, ri in enumerate(R):
    for (o, c, a0, a1) in edges(ri):
        for j, rj in enumerate(R):
            if j <= i:
                continue
            for (o2, c2, b0, b1) in edges(rj):
                if o2 == o and abs(c2 - c) < 1e-6:
                    ov = overlap(a0, a1, b0, b1)
                    if not ov:
                        continue
                    key = (i, j, o, round(c, 3), round(ov[0], 3), round(ov[1], 3))
                    if key in seen:
                        continue
                    seen.add(key)
                    if ri['unit'] is None and rj['unit'] is None:
                        continue
                    same = ri['unit'] == rj['unit']
                    if same:
                        op = (ri['open_to'] == rj['typ']) or (rj['open_to'] == ri['typ'])
                        op = op or (ri['typ'] == rj['typ'] and ri['typ'] in ('corridor', 'balcony'))
                        t = 0.0 if op else 0.1
                    else:
                        t = 0.2
                    p = [(ov[0], c), (ov[1], c)] if o == 'H' else [(c, ov[0]), (c, ov[1])]
                    walls.append(dict(path=p, thickness=t))

walls.append(dict(path=[[34.6, 2.6], [34.6, 8.21]], thickness=0.2))

# core enclosure rings
for ck in RCORES:
    ring = ck.buffer(0.1, join_style=2).exterior.coords
    walls.append(dict(path=[[round(u, 3), round(v, 3)] for u, v in ring], thickness=0.2))

def merge(walls):
    groups = {}
    for w in walls:
        if len(w['path']) > 2:
            continue
        (x0, y0), (x1, y1) = w['path']
        if abs(y0 - y1) < 1e-9:
            key = ('H', round(y0, 3), w['thickness'])
            seg = (min(x0, x1), max(x0, x1))
        else:
            key = ('V', round(x0, 3), w['thickness'])
            seg = (min(y0, y1), max(y0, y1))
        groups.setdefault(key, []).append(seg)
    res = [w for w in walls if len(w['path']) > 2]
    for key, segs in groups.items():
        segs.sort()
        cur = list(segs[0])
        emit = []
        for s in segs[1:]:
            if s[0] <= cur[1] + 1e-6:
                cur[1] = max(cur[1], s[1])
            else:
                emit.append(tuple(cur)); cur = list(s)
        emit.append(tuple(cur))
        for (a, b) in emit:
            o, c, t = key
            p = [(a, c), (b, c)] if o == 'H' else [(c, a), (c, b)]
            res.append(dict(path=p, thickness=t))
    return res

walls = merge(walls)
labels = []
pub_done = False
for r in R:
    if r['unit'] is None:
        if pub_done:
            continue
        pub_done = True
    labels.append(dict(at=[(r['u0']+r['u1'])/2, (r['v0']+r['v1'])/2], type=r['typ'], unit=r['unit'], _rect=r))

# ---------------------------------------------------------------- doors (rot frame)
D = []
def door(u, v, w, k):
    D.append(dict(at=[u, v], width=w, kind=k))

# unit 0
door(14.2, 0.0, 1.0, 'entrance')
door(11.5, 3.4, 0.8, 'room')
door(12.5, 2.2, 0.8, 'room')
door(15.6, 2.2, 0.7, 'room')
door(15.6, 5.0, 0.7, 'room')
door(15.6, 8.0, 0.7, 'room')
door(12.0, 9.2, 0.8, 'room')
door(12.3, -2.9, 0.8, 'room')
door(10.8, 5.5, 0.9, 'room')
door(10.8, -5.0, 0.9, 'room')
door(17.0, 11.0, 0.9, 'room')
# unit 1
door(15.5, -0.9, 1.0, 'entrance')
door(15.9, -2.6, 0.8, 'room')
door(19.4, -2.6, 0.8, 'room')
door(22.9, -2.6, 0.8, 'room')
door(26.5, -5.9, 0.7, 'room')
door(26.5, -3.6, 0.7, 'room')
door(26.9, -1.7, 0.7, 'room')
door(30.2, -2.6, 0.7, 'room')
door(27.5, -2.6, 0.8, 'room')
door(32.5, -2.6, 0.7, 'room')
# unit 2
door(21.5, 1.5, 1.0, 'entrance')
door(23.0, 5.5, 0.8, 'room')
door(26.1, 5.5, 0.8, 'room')
door(22.4, 2.6, 0.7, 'room')
door(24.0, 2.6, 0.7, 'room')
door(28.6, 2.6, 0.8, 'room')
door(29.5, 1.7, 0.7, 'room')
door(33.3, 2.6, 0.7, 'room')
door(34.6, 8.8, 0.8, 'room')
door(38.0, 8.21, 0.9, 'room')
door(34.0, -4.0, 0.9, 'room')
# unit 3 (mirror of unit 0)
door(41.8, -1.8, 0.9, 'room')
for d in D[:10]:
    u = 56.0 - d['at'][0]
    if abs(u - 45.2) < 1e-6:
        u = 45.5
    door(u, d['at'][1], d['width'], d['kind'])

import geom
geom.OUTLINE = ROUT
geom.CORES = RCORES
comps, solid = compute(dict(facade=0.3, walls=walls, labels=[], doors=[]))
for lab in labels:
    r = lab.pop('_rect')
    rb = box(r['u0'], r['v0'], r['u1'], r['v1'])
    best, ba = None, -1
    for c in comps:
        a = rb.intersection(c).area
        if a > ba:
            ba, best = a, c
    pt = best.representative_point()
    lab['at'] = [pt.x, pt.y]
layout_uv = dict(facade=0.3, walls=walls, labels=labels, doors=D)
json.dump(layout_uv, open('/home/agent/work/layout_uv.json', 'w'), indent=1)
comps, solid = compute(layout_uv)
print('components:', len(comps))
lab_hit = {}
for li, lab in enumerate(labels):
    pt = Point(lab['at'])
    hits = [i for i, c in enumerate(comps) if c.contains(pt)]
    if len(hits) != 1:
        print('LABEL PROBLEM', li, lab['type'], lab['unit'], hits)
    else:
        lab_hit.setdefault(hits[0], []).append(li)
print('unlabelled comps:', [(i, round(c.area, 2), [round(v,2) for v in c.bounds]) for i, c in enumerate(comps) if i not in lab_hit])
print('multi-label comps:', [(i, [labels[l]['type'] for l in ls]) for i, ls in lab_hit.items() if len(ls) > 1])
tot = {}
for i, ls in lab_hit.items():
    for l in ls:
        u = labels[l]['unit']
        tot[u] = tot.get(u, 0) + comps[i].area
print('net per unit:', {k: round(v, 1) for k, v in sorted(tot.items(), key=lambda x: (x[0] is None, x[0]))})
cov = (sum(c.area for c in comps) + solid.intersection(ROUT).area) / ROUT.area
print('coverage', round(cov, 4))
for i, c in enumerate(comps):
    types = [(labels[l]['type'], labels[l]['unit']) for l in lab_hit.get(i, [])]
    print(i, round(c.area, 2), types)
