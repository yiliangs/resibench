import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, LinearRing, Point
from shapely.ops import unary_union
from shapely import affinity

ANG = 25.0
DATA = json.load(open('/home/agent/work/input.json'))
OUT_W = Polygon(DATA['outline'])
CORES_W = [Polygon(c['polygon']) for c in DATA['cores']]
rot = lambda g: affinity.rotate(g, -ANG, origin=(0, 0))
inv = lambda g: affinity.rotate(g, ANG, origin=(0, 0))
OUT = rot(OUT_W)
CORES = [rot(c) for c in CORES_W]
FACADE = 0.3

B0 = float(sys.argv[1]) if len(sys.argv) > 1 else 5.85    # unit0 loggia wall
B1 = float(sys.argv[2]) if len(sys.argv) > 2 else 35.30   # unit1 loggia wall

SR = 0.20                       # stair wall thickness
ST_W, ST_S, ST_E, ST_N = CORES[1].bounds
U0E = ST_W - SR                 # unit0 room face at stair
U0W = ST_W - SR / 2             # wall centreline there
U1F = ST_E + SR                 # unit1 room face at stair
U1C = ST_E + SR / 2             # wall centreline there

walls, labels, doors = [], [], []


def W(path, th):
    walls.append(([(round(x, 4), round(y, 4)) for x, y in path], th))


def fcap(p, d):
    p = np.array(p, float); d = np.array(d, float); d /= np.linalg.norm(d)
    ray = LineString([tuple(p), tuple(p + 100 * d)])
    seg = ray.intersection(OUT)
    if seg.geom_type == 'MultiLineString':
        seg = min(seg.geoms, key=lambda g: Point(tuple(p)).distance(g))
    return tuple(p + max(seg.length - 0.15, 0.0) * d)


def vfull(s, th, seed=3.0):
    W([fcap((s, seed), (0, -1)), fcap((s, seed), (0, 1))], th)


# ---- stair enclosure --------------------------------------------------------
W(list(CORES[1].buffer(SR / 2, join_style=2).exterior.coords), SR)

# ---- shafts hugging walls ---------------------------------------------------
# shaft 4 (unit0, north facade), shaft 0 & 7 (unit0 at stair), shaft 5 (unit1 at stair),
# shaft 3 (unit1 north facade): rings that overlap the facade / stair wall
for i in (0, 4, 5, 7, 3):
    th = 0.2
    rr = CORES[i].buffer(th / 2, join_style=2)
    W(list(rr.exterior.coords), th)

# ============================ UNIT 0 =========================================
h0, h1 = 3.00, 4.40            # hall wall centrelines
hs = 8.60                      # hall west end
sp = 11.60                     # living/bedroom | kitchen/bath
bt = 1.00                      # bath south wall

vfull(B0, 0.2)
W([(hs, h0), (U0W, h0)], 0.1)
W([(hs, h1), (U0W, h1)], 0.1)
W([(hs, h0), (hs, h1)], 0.1)
W([(B0, h0), (hs, h0)], 0.1)
W([(B0, h1), (sp, h1)], 0.1)
W([(sp, h1), fcap((sp, h1), (0, 1))], 0.1)
W([(sp, bt), (sp, h0)], 0.1)
W([(sp, bt), (14.65, bt)], 0.1)

labels += [((B0 + hs) / 2, 0.6, 'living', 0),
           ((B0 + sp) / 2, 6.0, 'bedroom', 0),
           ((sp + U0E) / 2, 6.2, 'kitchen', 0),
           (12.0, (h0 + h1) / 2, 'corridor', 0),
           ((sp + U0E) / 2, 2.0, 'bathroom', 0),
           ((B0 + hs) / 2, 3.7, 'storeroom', 0),
           (B0 - 1.0, 2.5, 'balcony', 0)]
doors += [(U0W, (h0 + h1) / 2, 1.0, 'entrance'),
          (10.2, h0, 0.85, 'room'), (10.2, h1, 0.85, 'room'),
          (13.2, h1, 0.85, 'room'), (13.2, h0, 0.8, 'room'),
          (hs, 3.7, 0.8, 'room'),
          (B0, 0.6, 0.9, 'room')]

# ============================ UNIT 1 =========================================
c0 = 4.31                      # corridor south wall centreline  (rooms | corridor)
cN = 5.66                      # service wall centreline, th .2 -> faces 5.56 / 5.76
ce = 30.00                     # corridor east end / kitchen|dining / bed4|living
wc_e = 19.30                   # wc | bath1
b2w, b2e = 23.22, 26.00        # bath2
liv_t = 5.56                   # living | dining wall centreline

vfull(B1, 0.2)
W([(U1C, c0), (ce, c0)], 0.1)                       # corridor south wall
W([(U1C, cN), (ce, cN)], 0.2)                       # corridor north / service wall
vfull(ce, 0.1)                                      # corridor end + kitchen|dining + bed4|living
W([(ce, liv_t), (B1, liv_t)], 0.1)                  # living | dining
for s in (20.94, 23.96, 26.98):
    W([fcap((s, c0), (0, -1)), (s, c0)], 0.1)
W([(wc_e, cN), fcap((wc_e, cN), (0, 1))], 0.1)      # wc | bath1
W([(b2e, cN), fcap((b2e, cN), (0, 1))], 0.1)        # bath2 | kitchen

# shaft 6 (20.29..22.88 x 5.76..5.86)
W([(20.24, cN), (20.24, 5.91)], 0.1)
W([(22.93, cN), (22.93, 5.91)], 0.1)
W([(20.24, 5.91), (23.00, 5.91)], 0.1)
# shaft 8 (23.04..23.63 x 5.76..5.94)
W([(23.00, 6.005), (23.68, 6.005)], 0.13)
W([(23.68, cN), (23.68, 6.005)], 0.1)
# shaft 2 (23.05..23.12 x 6.07..7.77)
W([(23.00, 5.91), fcap((23.00, 6.5), (0, 1))], 0.1)
W([(23.17, 6.00), fcap((23.17, 6.5), (0, 1))], 0.1)
W([(23.00, 7.87), (23.17, 7.87)], 0.2)

labels += [(18.6, 6.9, 'bathroom', 1),
           (21.0, 7.0, 'bathroom', 1),
           (24.8, 7.0, 'bathroom', 1),
           (28.0, 6.9, 'kitchen', 1),
           ((ce + B1) / 2, 6.9, 'dining', 1),
           (19.4, 2.0, 'bedroom', 1), (22.45, 2.0, 'bedroom', 1),
           (25.47, 2.0, 'bedroom', 1), (28.49, 2.0, 'bedroom', 1),
           ((ce + B1) / 2, 2.0, 'living', 1),
           (24.0, 4.96, 'corridor', 1),
           (B1 + 1.2, 3.0, 'balcony', 1)]
doors += [(U1C, 4.96, 1.0, 'entrance'),
          (18.6, cN, 0.8, 'room'), (19.75, cN, 0.8, 'room'),
          (24.8, cN, 0.8, 'room'), (28.0, cN, 0.85, 'room'),
          (19.43, c0, 0.85, 'room'), (22.45, c0, 0.85, 'room'),
          (25.47, c0, 0.85, 'room'), (28.49, c0, 0.85, 'room'),
          (32.5, liv_t, 0.9, 'room'), (B1, 2.0, 0.9, 'room'),
          (ce, 4.96, 0.9, 'room')]

# ---------------- emit -------------------------------------------------------
def tw(pts):
    closed = pts[0] == pts[-1] and len(pts) > 3
    out = []
    for s, t in pts:
        p = inv(Point(s, t))
        q = [round(p.x, 2), round(p.y, 2)]
        if not out or out[-1] != q:
            out.append(q)
    if closed and out[0] != out[-1]:
        out.append(out[0])
    return out


layout = {'facade': FACADE,
          'walls': [{'path': tw(p), 'thickness': th} for p, th in walls],
          'labels': [], 'doors': []}
for s, t, ty, u in labels:
    p = inv(Point(s, t))
    d = {'at': [round(p.x, 2), round(p.y, 2)], 'type': ty}
    if u is not None:
        d['unit'] = u
    layout['labels'].append(d)
for s, t, w, k in doors:
    p = inv(Point(s, t))
    layout['doors'].append({'at': [round(p.x, 2), round(p.y, 2)], 'width': w, 'kind': k})
import re
txt = json.dumps(layout, separators=(', ', ': '))
txt = re.sub(r'\}, \{', '},\n  {', txt)
txt = txt.replace('"walls": [', '"walls": [\n  ').replace('"labels": [', '\n "labels": [\n  ').replace('"doors": [', '\n "doors": [\n  ')
txt = txt.replace(']}', ']\n}')
open('/home/agent/work/layout.json', 'w').write(txt + '\n')

# ---------------- verify -----------------------------------------------------
def band(path, th):
    g = LinearRing(path) if path[0] == path[-1] and len(path) > 3 else LineString(path)
    return g.buffer(th / 2 + 1e-9, cap_style=2, join_style=2)


wb = [band(w['path'], w['thickness']) for w in layout['walls'] if w['thickness'] > 0]
solid = unary_union(wb + CORES_W)
free = OUT_W.buffer(-FACADE, join_style=2)
spaces = free.difference(solid)
comps = [g for g in (spaces.geoms if spaces.geom_type == 'MultiPolygon' else [spaces]) if g.area > 1e-4]
print('B0=%.2f B1=%.2f  components: %d' % (B0, B1, len(comps)))
owner = {}
for l in layout['labels']:
    pt = Point(l['at'])
    hit = [i for i, c in enumerate(comps) if c.contains(pt)]
    if len(hit) != 1:
        print('  LABEL PROBLEM', l, hit)
    else:
        owner.setdefault(hit[0], []).append(l)
tot = {0: 0.0, 1: 0.0}
for i, c in enumerate(comps):
    ls = owner.get(i, [])
    tag = ','.join(f"{l['type']}#{l.get('unit','-')}" for l in ls) or 'UNLABELLED'
    if not ls and c.area > 0.05:
        print(f'  !! unlabelled {c.area:.2f} at {[round(v,2) for v in rot(c).bounds]}')
    if len(ls) > 1:
        print('  !! shared space', tag, round(c.area, 2))
    if ls:
        print(f'  {tag:22s} {c.area:7.2f}   bounds {[round(v,2) for v in rot(c).bounds]}')
        for l in ls:
            if l.get('unit') is not None and l['type'] != 'balcony':
                tot[l['unit']] += c.area
print('net', {k: round(v, 2) for k, v in tot.items()}, 'target 73 / 144',
      'err', round(tot[0] - 73, 2), round(tot[1] - 144, 2))
for i, w in enumerate(wb):
    for j, c in enumerate(CORES_W):
        a = w.intersection(c).area
        if a > 1e-6:
            print('  wall', i, layout['walls'][i]['thickness'], 'overlaps core', j, DATA['cores'][j]['type'], round(a, 4))
print('wall/core overlap:', round(sum(w.intersection(c).area for w in wb for c in CORES_W), 4))
print('wall outside outline:', round(unary_union(wb).difference(OUT_W).area, 4))

# door connectivity
cuts = []
for d in layout['doors']:
    pt = Point(d['at']); best = None
    for w in layout['walls']:
        if w['thickness'] <= 0:
            continue
        ls = LineString(w['path']); dist = ls.distance(pt)
        if dist < 0.06 and (best is None or dist < best[0]):
            best = (dist, w)
    if best is None:
        print('  DOOR NOT ON WALL', d); continue
    w = best[1]; ls = LineString(w['path']); f = ls.project(pt)
    a = ls.interpolate(max(f - 0.02, 0)); b = ls.interpolate(min(f + 0.02, ls.length))
    v = np.array([b.x - a.x, b.y - a.y]); v /= np.linalg.norm(v)
    n = np.array([-v[1], v[0]]); hw = d['width'] / 2; ht = w['thickness'] / 2 + 0.03
    c = np.array([pt.x, pt.y])
    cuts.append(Polygon([c - hw*v - ht*n, c + hw*v - ht*n, c + hw*v + ht*n, c - hw*v + ht*n]))
opened = free.difference(solid.difference(unary_union(cuts)))
oc = [g for g in (opened.geoms if opened.geom_type == 'MultiPolygon' else [opened]) if g.area > 1e-4]
groups = {}
for l in layout['labels']:
    pt = Point(l['at'])
    for i, c in enumerate(oc):
        if c.contains(pt):
            groups.setdefault(i, []).append(f"{l['type']}#{l.get('unit','-')}")
print('door-connected groups:')
for i, g in groups.items():
    print('  ', round(oc[i].area, 2), g)
