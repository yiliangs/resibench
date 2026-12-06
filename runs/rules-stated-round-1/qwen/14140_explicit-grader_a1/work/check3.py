import math
import numpy as np
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
import build as B

polys, blocked, inner = B.reconstruct()
rooms = []
for p in polys:
    for e in B.L:
        if p.contains(Point(e['at'])):
            rooms.append({'poly': p, 'type': e['type'], 'unit': e.get('unit')})
            break
pub = [r['poly'] for r in rooms if r['unit'] is None]
stairs = [g for t, g in B.CORES_UV if t == 'staircase']
print('public corridor pieces:', [round(p.area, 2) for p in pub])

# rule 9: 1.2 m disc from each entrance to a staircase
ent = {0: (5.98, 6.40), 1: (9.50, 5.77), 2: (25.50, 7.27), 3: (30.955, 6.20)}
for u, pt in ent.items():
    ok = False
    if any(Point(pt).distance(st) < 0.3 for st in stairs):
        ok = True
    for cp in pub:
        if cp.distance(Point(pt)) > 0.3:
            continue
        for st in stairs:
            free = unary_union([cp, st]).buffer(-0.6, join_style=2)
            if free.is_empty:
                continue
            # point 0.6 inside corridor from door
            c = cp.centroid
            # find a point in eroded free near the door
            near = free.buffer(0.61).contains(Point(pt))
            # connectivity: eroded free single component touching stair
            comps = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
            for comp in comps:
                if comp.buffer(0.80).contains(Point(pt)) and comp.distance(st) < 0.61:
                    ok = True
    print(f'unit {u} entrance disc-route to stair: {"OK" if ok else "FAIL"}')

# clear width of corridors
for cp in pub:
    er = cp.buffer(-0.6, join_style=2)
    print('corridor piece area', round(cp.area, 2), 'eroded(0.6) area', round(er.area, 2),
          'bounds', tuple(round(x, 2) for x in cp.bounds))

# rule 29: living room disc-1.5 coverage parts >=4 m2
print('=== living pinch ===')
for r in rooms:
    if r['type'] != 'living':
        continue
    er = r['poly'].buffer(-0.75, join_style=2)
    comps = list(er.geoms) if er.geom_type == 'MultiPolygon' else [er]
    big = [c.area for c in comps if c.area >= 4.0]
    print('unit', r['unit'], 'living parts>=4m2:', len(big), [round(a, 1) for a in big])

# rule 23: hall ends (approx along centreline u' for strip halls)
print('=== hall door spans ===')
for u in range(4):
    hall = [r for r in rooms if r['unit'] == u and r['type'] == 'corridor']
    if not hall:
        continue
    hp = hall[0]['poly']
    ds = []
    for dr in B.DR:
        pt = Point(dr['at'])
        if hp.distance(pt) < 0.25:
            ds.append((dr['at'][0], dr['at'][1], dr['kind']))
    ds.sort()
    print('unit', u, 'hall bounds', tuple(round(x, 2) for x in hp.bounds), 'doors(u,v,kind):',
          [(round(a, 2), round(b, 2), k) for a, b, k in ds])
