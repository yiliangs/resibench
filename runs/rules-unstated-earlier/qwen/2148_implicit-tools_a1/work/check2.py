import design
from engine import simulate, ROUT, RCORES
from shapely.geometry import Point
from shapely.ops import unary_union
from collections import defaultdict

walls, labels, doors = design.walls, design.labels, design.doors
assigned, polys, units, public, unl = simulate(walls, labels, doors, 0.3, verbose=False)

unit_polys = defaultdict(list); public_polys = []
for lab, hit, area in assigned:
    if hit is None: continue
    if lab.get('unit') is None: public_polys.append(hit)
    else: unit_polys[lab['unit']].append((hit, lab['type']))

# wall solid union
solids = []
for w in walls:
    if w['thickness'] > 0:
        from shapely.geometry import LineString
        solids.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
wallsolid = unary_union(solids)

print('--- demising: unit rooms touching cores (distance<0.02) ---')
bad = 0
for u, rooms in unit_polys.items():
    for hit, typ in rooms:
        p = polys[hit]
        for t, core in RCORES:
            d = p.distance(core)
            if d < 0.02:
                # is there wall between? sample midpoint of closest points
                from shapely.ops import nearest_points
                a, b = nearest_points(p, core)
                mid = Point((a.x+b.x)/2, (a.y+b.y)/2)
                covered = wallsolid.covers(mid)
                if not covered:
                    print(f'  UNIT {u} {typ} touches {t} d={d:.3f} mid={mid.x:.2f},{mid.y:.2f} WALLED={covered}')
                    bad += 1
print('demising violations:', bad)

print('--- elevator access from public ---')
for t, core in RCORES:
    if t != 'elevator': continue
    touch = [i for i in public_polys if polys[i].distance(core) < 0.2]
    print('elevator touches public:', touch)

print('--- door sanity: each door adjacent to >=2 polys ---')
for d in doors:
    p = Point(d['at'])
    near = [i for i,q in enumerate(polys) if q.distance(p) < 0.2]
    if len(near) < 2:
        print('  door', d['at'], d['kind'], 'adjacent polys=', len(near))
print('total doors:', len(doors), 'entrances:', sum(1 for d in doors if d['kind']=='entrance'))
