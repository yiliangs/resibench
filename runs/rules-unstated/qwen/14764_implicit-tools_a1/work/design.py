import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(data['outline'])
cores = []
for c in data['cores']:
    p = c['polygon']
    poly = Polygon(p['exterior'], p['holes']) if isinstance(p, dict) else Polygon(p)
    cores.append((c['type'], poly))
core_union = unary_union([p for _, p in cores])

ANG = math.degrees(math.atan(0.073))
def to_world(g):
    return affinity.rotate(g, -ANG, origin=(0, 0))
def W(pts):
    w = to_world(LineString(pts))
    return [[round(x, 2), round(y, 2)] for x, y in w.coords]
def P(pt):
    w = to_world(Point(pt))
    return [round(w.x, 2), round(w.y, 2)]

FACADE = 0.3
walls, labels, doors = [], [], []
def wall(pts, t): walls.append((pts, t))
def label(pt, ty, u=None): labels.append((pt, ty, u))
def door(pt, w, k): doors.append((pt, w, k))

# ---- demising + public corridor (corridor x9.47..13.57, y7.4..9.64) ----
wall([(9.37, 7.4), (9.37, 13.4)], 0.2)        # unit0 | stair/elevator, corridor west end
wall([(11.5, 2.2), (11.5, 7.4)], 0.2)         # unit0 | unit1 (south)
wall([(9.37, 7.4), (21.2, 7.4)], 0.12)        # corridor south / unit1 middle-band north
wall([(13.645, 7.4), (13.645, 13.7)], 0.15)   # corridor east / stair east core wall
label((11.5, 8.6), 'corridor')
door((9.37, 8.5), 1.0, 'entrance')
door((12.9, 7.4), 1.0, 'entrance')

# ---- unit 0 ----
wall([(1.8, 1.7), (1.8, 13.05)], 0.1)         # west wing loggia divider
label((0.8, 7.5), 'balcony', 0)
door((1.8, 8.0), 1.0, 'room')                 # living -> loggia
wall([(1.7, 6.2), (9.37, 6.2)], 0.1)          # bedrooms north
wall([(5.6, 2.2), (5.6, 6.2)], 0.1)           # bedA | bedB
label((3.6, 4.2), 'bedroom', 0)
label((7.4, 4.2), 'bedroom', 0)
door((4.6, 6.2), 0.8, 'room')                 # bedA from living
door((7.6, 6.2), 0.8, 'room')                 # bedB from hall
wall([(6.7, 6.2), (6.7, 12.55)], 0.1)         # living | hall/kitchen
wall([(6.7, 9.0), (9.37, 9.0)], 0.0)          # hall | kitchen (open)
label((4.0, 9.5), 'living', 0)
label((8.0, 10.8), 'kitchen', 0)
label((8.0, 7.6), 'corridor', 0)
door((6.7, 7.5), 0.9, 'room')                 # hall -> living
wall([(9.37, 2.2), (9.37, 7.4)], 0.15)        # bedB | bath/store (SE block)
wall([(9.37, 4.95), (11.5, 4.95)], 0.1)       # bath | store
label((10.4, 6.2), 'bathroom', 0)
label((10.4, 3.6), 'storeroom', 0)
door((9.37, 6.8), 0.8, 'room')                # bath from hall
door((9.37, 3.5), 0.8, 'room')                # store from bedB

# ---- unit 1 ----
wall([(15.15, 2.2), (15.15, 5.4)], 0.0)       # kitchen | living (open)
wall([(11.5, 5.4), (14.75, 5.4)], 0.0)        # kitchen | hall (open)
label((13.3, 3.8), 'kitchen', 1)
wall([(14.75, 5.4), (14.75, 7.4)], 0.1)       # hall | bath
label((12.9, 6.4), 'corridor', 1)
wall([(16.95, 5.4), (16.95, 7.4)], 0.1)       # bath | store
wall([(14.75, 5.4), (18.75, 5.4)], 0.1)       # bath/store south
wall([(18.75, 5.4), (18.75, 7.4)], 0.1)       # store | living
label((15.5, 6.4), 'bathroom', 1)
label((17.5, 6.4), 'storeroom', 1)
door((15.9, 5.4), 0.8, 'room')
door((17.5, 5.4), 0.8, 'room')
label((18.0, 3.8), 'living', 1)
wall([(17.15, 7.4), (17.15, 12.55)], 0.1)     # bedA | bedB
label((15.4, 10.0), 'bedroom', 1)
label((18.9, 10.0), 'bedroom', 1)
door((14.2, 7.4), 0.8, 'room')                # bedA from hall
door((19.5, 7.4), 0.8, 'room')                # bedB from living
wall([(21.2, 1.7), (21.2, 7.4), (20.15, 7.4), (20.15, 10.75)], 0.1)  # east loggia west
wall([(20.15, 10.75), (22.7, 10.75)], 0.1)     # loggia north
label((22.2, 7.3), 'balcony', 1)
door((21.2, 6.3), 1.0, 'room')                # living -> loggia

out = {
    'facade': FACADE,
    'walls': [{'path': W(p), 'thickness': t} for p, t in walls],
    'labels': [({'at': P(pt), 'type': ty, 'unit': u} if u is not None else {'at': P(pt), 'type': ty}) for pt, ty, u in labels],
    'doors': [{'at': P(pt), 'width': w, 'kind': k} for pt, w, k in doors],
}
json.dump(out, open('/home/agent/work/layout.json', 'w'), indent=1)

# ---- check ----
facade_band = outline.difference(outline.buffer(-FACADE))
bands = [LineString(w['path']).buffer(w['thickness'] / 2, cap_style=2, join_style=2)
         for w in out['walls'] if w['thickness'] > 0]
wall_union = unary_union(bands)
free = outline.difference(unary_union([facade_band, wall_union, core_union]))
zero_hair = [LineString(w['path']).buffer(1e-6) for w in out['walls'] if w['thickness'] == 0]
if zero_hair:
    free = free.difference(unary_union(zero_hair))
polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
polys = [g for g in polys if g.area > 1e-4]
net = {0: 0.0, 1: 0.0}
used = 0.0
unl = 0.0
for g in polys:
    lab = next((l for l in out['labels'] if g.contains(Point(l['at']))), None)
    if lab is None:
        unl += g.area
        if g.area > 0.05:
            print('UNLABELED', round(g.area, 2), [round(v, 2) for v in g.bounds])
        continue
    used += g.area
    u = lab.get('unit')
    print(f"{lab['type']:10s} u={u} area={g.area:6.2f}")
    if u is not None and lab['type'] != 'balcony':
        net[u] += g.area
labeled_union = unary_union([g for g in polys if any(g.contains(Point(l['at'])) for l in out['labels'])])
covered = unary_union([facade_band, wall_union, core_union, labeled_union]).intersection(outline).area
print('NET', {k: round(v, 2) for k, v in net.items()}, 'targets 81/80')
print('unlabeled', round(unl, 2))
print('coverage', round(covered / outline.area * 100, 2), '%')
for d in out['doors']:
    p = Point(d['at'])
    if not any(LineString(w['path']).distance(p) < 0.06 for w in out['walls']):
        print('DOOR NOT ON WALL', d)
for l in out['labels']:
    p = Point(l['at'])
    if facade_band.contains(p) or wall_union.contains(p) or core_union.contains(p):
        print('LABEL IN WALL', l)
