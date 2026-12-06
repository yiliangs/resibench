import json
from shapely.geometry import Point, LineString
from check import OUTLINE, CORES, evaluate, door_check, components

layout = json.load(open('/home/agent/work/layout.json'))
print("== wall vertices outside outline ==")
for w in layout['walls']:
    for x, y in w['path']:
        if not OUTLINE.buffer(0.01).covers(Point(x, y)):
            print("OUTSIDE:", (x, y), w['path'])
print("== wall/core overlap (expected: core-edge walls & shaft rings) ==")
from check import wall_band
for i, w in enumerate(layout['walls']):
    b = wall_band(w)
    for j, c in enumerate(CORES):
        a = b.intersection(c).area
        if a > 0.01:
            print(f"wall {i} overlaps core {j} by {a:.3f} m2")
print("== totals vs targets ==")
tot, probs, rows, polys, assign = evaluate(layout, verbose=False)
targets = {0: 91, 1: 92, 2: 91, 3: 91}
for u, t in targets.items():
    print(f"unit {u}: {tot.get(u,0):.2f} / {t}  ({(tot.get(u,0)-t)/t*100:+.2f}%)")
print("public:", round(tot.get('public', 0), 2))
for p in probs:
    print("PROBLEM:", p)
print("== room convention ==")
from collections import Counter
cnt = {}
for (u, t, a, f, b) in rows:
    if u is not None:
        cnt.setdefault(u, Counter())[t] += 1
for u, c in sorted(cnt.items()):
    rooms = c['living'] + c['bedroom'] + 0.5 * c['kitchen'] + c['dining']
    print(u, dict(c), "->", rooms, "rooms")
print("== doors ==")
for m in door_check(layout):
    if 'None' in m or '<->' not in m:
        print("BAD:", m)
    else:
        a, b = m.split('comps ')[1].split(' <-> ')
        if a == b:
            print("SAME-COMP:", m)
print("door check done")
