import json
from collections import defaultdict
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, split
from geom import INP

out = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(INP['outline'])
cores = [Polygon(c['polygon']) for c in INP['cores']]
FAC = out['facade']
facade_band = outline.difference(outline.buffer(-FAC))
half = unary_union([LineString(w['path']).buffer(w['thickness'] / 2, cap_style=2)
                    for w in out['walls'] if w['thickness'] > 0])
zero = [LineString(w['path']) for w in out['walls'] if w['thickness'] == 0]
core_union = unary_union(cores)

free = outline.difference(facade_band).difference(half).difference(core_union)
# cut by zero-thickness separators (extend ends a touch)
def ext(ls, e=0.08):
    c = list(ls.coords)
    a, b = c[0], c[-1]
    import numpy as np
    a = np.array(a); b = np.array(b)
    d1 = (a - b); d1 /= (np.linalg.norm(d1) or 1)
    d2 = (b - a); d2 /= (np.linalg.norm(d2) or 1)
    return LineString([tuple(a + d1 * e)] + c[1:-1] + [tuple(b + d2 * e)])

cutters = [ext(z) for z in zero]
rooms = []
geoms = free.geoms if hasattr(free, 'geoms') else [free]
for g in geoms:
    if g.geom_type != 'Polygon':
        continue
    pieces = [g]
    for cl in cutters:
        nxt = []
        for pg in pieces:
            if pg.intersects(cl):
                try:
                    nxt.extend(split(pg, cl).geoms)
                except Exception:
                    nxt.append(pg)
            else:
                nxt.append(pg)
        pieces = nxt
    rooms.extend([x for x in pieces if x.area > 0.02])

labels = out['labels']
def room_label(g):
    for lab in labels:
        if g.contains(Point(lab['at'])):
            return lab
    return None

byunit = defaultdict(float)
unlabeled = []
room_list = []
for g in rooms:
    lab = room_label(g)
    if lab:
        byunit[lab.get('unit')] += g.area
        room_list.append((lab, g))
        print(f"  u{lab.get('unit')} {lab['type']:9s} {g.area:6.2f}")
    else:
        unlabeled.append((round(g.area, 3), tuple(round(v, 2) for v in g.representative_point().coords[0])))
print('rooms', len(room_list), 'unlabeled', unlabeled)
print('unit nets', {k: round(v, 2) for k, v in sorted(byunit.items(), key=lambda x: (x[0] is None, x[0]))})

# coverage
covered = unary_union([g for _, g in room_list] + [core_union, facade_band, half])
print('coverage %', round(covered.intersection(outline).area / outline.area * 100, 2))

print('--- door connectivity ---')
for dr in out['doors']:
    p = Point(dr['at']).buffer(0.12)
    adj = [lab for lab, g in room_list if g.intersects(p)]
    types = [(a.get('unit'), a['type']) for a in adj]
    near_core = any(c.distance(Point(dr['at'])) < 0.25 for c in cores)
    ok = (len(adj) >= 2) or (dr['kind'] == 'entrance' and len(adj) >= 1 and near_core)
    print(f"  {'OK ' if ok else 'CHK'} {dr['kind']:8s} -> {types}")
