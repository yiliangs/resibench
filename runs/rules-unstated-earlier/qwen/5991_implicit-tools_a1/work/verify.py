import json
import sys
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from geom import DATA, OUTLINE, CORES, PROG, interior, wall_band
from png import Canvas

L = json.load(open('/home/agent/work/layout.json'))
FAC = L['facade']
IN = interior(FAC)
CORE = unary_union([g for t, g in CORES])

bands = []
zero = []
for w in L['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        bands.append(wall_band(w['path'], w['thickness']))
    else:
        zero.append(ls)
WB = unary_union(bands) if bands else Polygon()

free = IN.difference(CORE).difference(WB)
polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]


def split_zero(p):
    out = [p]
    for ls in zero:
        nxt = []
        for q in out:
            if q.intersects(ls):
                r = split(q, ls)
                nxt.extend(list(r.geoms) if r.geom_type == 'GeometryCollection' else [r])
            else:
                nxt.append(q)
        out = [g for g in nxt if g.geom_type == 'Polygon' and g.area > 1e-6]
    return out


regions = []
for p in polys:
    regions.extend(split_zero(p))
regions = [r for r in regions if r.area > 0.05]

labels = []
for lb in L['labels']:
    pt = Point(lb['at'])
    hit = None
    for i, r in enumerate(regions):
        if r.contains(pt):
            hit = i
            break
    labels.append((lb, hit))
    if hit is None:
        print('LABEL NOT IN ANY REGION:', lb)

lab_of = {}
for lb, i in labels:
    if i is not None:
        if i in lab_of:
            print('DUPLICATE LABEL in region', i, lab_of[i], lb)
        lab_of[i] = lb

untarget = {p['unit_index']: p['net_area'] for p in PROG}
unit_area = {}
unit_rooms = {}
unused = 0.0
unlabelled = []
for i, r in enumerate(regions):
    lb = lab_of.get(i)
    if lb is None:
        unused += r.area
        unlabelled.append((round(r.area, 2), [round(v, 2) for v in r.centroid.coords[0]]))
        continue
    u = lb.get('unit')
    if u is not None and lb['type'] != 'balcony':
        unit_area[u] = unit_area.get(u, 0) + r.area
        unit_rooms.setdefault(u, []).append((lb['type'], round(r.area, 2)))
    print(f"region {i:2d} unit={u} {lb['type']:10s} area={r.area:7.2f} centroid={[round(v,2) for v in r.centroid.coords[0]]}")

print('\n--- unit totals ---')
for p in PROG:
    u = p['unit_index']
    a = unit_area.get(u, 0)
    rooms = unit_rooms.get(u, [])
    nroom = sum(1 for t, _ in rooms if t in ('living', 'bedroom')) + 0.5 * sum(1 for t, _ in rooms if t == 'kitchen')
    print(f"unit {u}: net={a:7.2f} target={p['net_area']} dev={100*(a-p['net_area'])/p['net_area']:+6.1f}%  rooms={nroom} target={p['rooms']}  {rooms}")
print('unused area', round(unused, 2), f'({100*unused/OUTLINE.area:.1f}% of plate)')
print('unlabelled regions:', sorted(unlabelled, reverse=True)[:15])

# ---- doors ----
def wall_dir(pt):
    best = None
    bd = 1e9
    for w in L['walls']:
        ls = LineString(w['path'])
        d = ls.distance(pt)
        if d < bd:
            bd = d
            best = w
    if best is None or bd > 0.3:
        return None, None
    ls = LineString(best['path'])
    coords = list(ls.coords)
    seg = None
    sd = 1e9
    for a, b in zip(coords[:-1], coords[1:]):
        s = LineString([a, b])
        d = s.distance(pt)
        if d < sd:
            sd = d
            seg = (np.array(a), np.array(b))
    d = seg[1] - seg[0]
    d = d / np.linalg.norm(d)
    return d, best['thickness']


def opening(pt, w, d, t):
    c = np.array(pt)
    n = np.array([-d[1], d[0]])
    hl = w / 2
    ht = (t + 0.06) / 2
    pts = [c - d * hl - n * ht, c + d * hl - n * ht, c + d * hl + n * ht, c - d * hl + n * ht]
    return Polygon(pts)


edges = []
for dr in L['doors']:
    pt = Point(dr['at'])
    d, t = wall_dir(pt)
    if d is None:
        print('DOOR NOT ON WALL:', dr)
        continue
    O = opening(dr['at'], dr['width'], d, t if t else 0.02)
    touch = [i for i, r in enumerate(regions) if r.distance(O) < 0.02 and r.intersects(O.buffer(0.005))]
    labs = [lab_of.get(i) for i in touch]
    edges.append((dr, touch, labs))
    us = set(l.get('unit') if l else None for l in labs)
    print('door', dr['kind'], dr['at'], 'w', dr['width'], '->', [(l['type'], l.get('unit')) if l else None for l in labs])
    if len(touch) < 2:
        print('   !! door connects <2 regions')
    if dr['kind'] == 'entrance':
        if not (None in us and any(u is not None for u in us)):
            print('   !! entrance does not link unit<->public')
    else:
        if len(us) > 1:
            print('   !! room door links different units/public')

# connectivity per unit
import collections
adj = collections.defaultdict(set)
for dr, touch, labs in edges:
    for a in touch:
        for b in touch:
            if a != b:
                adj[a].add(b)
# open-plan (zero thickness) adjacency
for ls in zero:
    touch = [i for i, r in enumerate(regions) if r.distance(ls) < 0.02]
    for a in touch:
        for b in touch:
            if a != b:
                adj[a].add(b)
for p in PROG:
    u = p['unit_index']
    idxs = [i for i, lb in lab_of.items() if lb.get('unit') == u]
    if not idxs:
        continue
    seen = {idxs[0]}
    stack = [idxs[0]]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen and lab_of.get(y, {}).get('unit') == u:
                seen.add(y)
                stack.append(y)
    if seen != set(idxs):
        print(f'!! unit {u} disconnected rooms:', [lab_of[i]['type'] for i in set(idxs) - seen])
    ent = [dr for dr, touch, labs in edges if dr['kind'] == 'entrance' and any(lab_of.get(i, {}).get('unit') == u for i in touch)]
    if not ent:
        print(f'!! unit {u} has no entrance door')
    for i in idxs:
        if not any(i in touch for dr, touch, labs in edges):
            print(f'!! unit {u} room {lab_of[i]["type"]} has no door')

# public corridor touches stairs?
pub = [i for i, lb in lab_of.items() if lb.get('unit') is None and lb['type'] == 'corridor']
for t, g in CORES:
    if t == 'staircase':
        dmin = min(regions[i].distance(g) for i in pub) if pub else 99
        print('stair distance to public corridor:', round(dmin, 3))

# demising: different-unit regions must not touch; unit regions must not touch cores
for i in range(len(regions)):
    li = lab_of.get(i)
    if li is None:
        continue
    ui = li.get('unit')
    if ui is not None:
        if regions[i].distance(CORE) < 0.02:
            print(f'!! unit {ui} {li["type"]} touches core without wall')
    for j in range(i + 1, len(regions)):
        lj = lab_of.get(j)
        if lj is None:
            continue
        uj = lj.get('unit')
        if ui != uj and regions[i].distance(regions[j]) < 0.02:
            print(f'!! demising gap between {li["type"]}/{ui} and {lj["type"]}/{uj}')

# daylight: habitable rooms should touch facade
for i, lb in lab_of.items():
    if lb['type'] in ('living', 'bedroom', 'kitchen'):
        d = regions[i].distance(OUTLINE.boundary)
        ok = d <= 0.35
        if not ok:
            for j, lj in lab_of.items():
                if lj.get('unit') == lb.get('unit') and lj['type'] == 'balcony' and regions[i].distance(regions[j]) < 0.25:
                    ok = True
                if lj.get('unit') == lb.get('unit') and lj['type'] == 'living' and lb['type'] == 'kitchen' and regions[i].distance(regions[j]) < 0.05:
                    ok = True
        if not ok:
            print(f'!! no facade access: unit {lb.get("unit")} {lb["type"]} dist={d:.2f}')
    if lb['type'] == 'bedroom' and regions[i].area < 8.5:
        print(f'!! small bedroom unit {lb.get("unit")} {regions[i].area:.1f}')
    if lb['type'] == 'living' and regions[i].area < 14:
        print(f'!! small living unit {lb.get("unit")} {regions[i].area:.1f}')

# ---- render ----
c = Canvas(-1, -1, 43, 40, ppm=26)
c.fill(OUTLINE, (225, 225, 225))
c.fill(IN, (252, 252, 248))
cols = {0: (255, 230, 200), 1: (200, 230, 255), 2: (210, 245, 210), 3: (245, 215, 245)}
for i, r in enumerate(regions):
    lb = lab_of.get(i)
    if lb is None:
        c.fill(r, (235, 235, 235))
    elif lb.get('unit') is None:
        c.fill(r, (255, 255, 220))
    else:
        c.fill(r, cols[lb['unit']])
c.fill(WB, (60, 60, 60))
for ls in zero:
    c.stroke(ls, (150, 150, 150), 1)
for t, g in CORES:
    c.fill(g, (120, 120, 200) if t == 'staircase' else (200, 120, 120))
c.stroke(OUTLINE.boundary, (0, 0, 0), 2)
for dr in L['doors']:
    c.dot(dr['at'][0], dr['at'][1], (255, 0, 0) if dr['kind'] == 'entrance' else (0, 150, 0), 3)
for lb in L['labels']:
    c.dot(lb['at'][0], lb['at'][1], (0, 0, 0), 1)
    c.text(lb['at'][0] + 0.15, lb['at'][1] + 0.15, lb['type'][:4] + str(lb.get('unit', '')), (0, 0, 0))
c.save('/home/agent/work/layout.png')
print('rendered layout.png')
