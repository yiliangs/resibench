import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
import build as b

# export extended paths (seal junctions), rounded 2dp
def ext_path(path, t):
    pts = [b.to_xy(p) for p in path]
    if t > 0 and t != 0.16 and pts[0] != pts[-1]:
        for end in (0, -1):
            a, b2 = (pts[0], pts[1]) if end == 0 else (pts[-1], pts[-2])
            dx, dy = a[0]-b2[0], a[1]-b2[1]
            n = math.hypot(dx, dy)
            pts[end] = (round(a[0]+dx/n*0.06, 2), round(a[1]+dy/n*0.06, 2))
    return pts

out = {"facade": b.FAC, "walls": [], "labels": [], "doors": []}
for path, t in b.walls:
    out["walls"].append({"path": ext_path(path, t), "thickness": t})
for at, typ, unit in b.labels:
    lab = {"at": list(b.to_xy(at)), "type": typ}
    if unit is not None:
        lab["unit"] = unit
    out["labels"].append(lab)
for at, w, kind, d in b.doors:
    out["doors"].append({"at": list(b.to_xy(at)), "width": w, "kind": kind})

# ---- checks ----
bands = [LineString(ext_path(p, t)).buffer(t/2, cap_style=2, join_style=2)
         for p, t in b.walls if t > 0]
wu = unary_union(bands)
print('wall-core overlap:')
for c, cd in zip(b.cores, b.data['cores']):
    ov = wu.intersection(c).area
    print(' ', cd['type'], round(ov, 4))
print('wall outside outline:', round(wu.difference(b.outline).area, 3))

print('door checks:')
for at, w, kind, d in b.doors:
    p = Point(b.to_xy(at))
    on = [i for i, (path, t) in enumerate(b.walls)
          if t > 0 and LineString(ext_path(path, t)).distance(p) <= t/2 + 0.03]
    f = b.find(b.opened, at)
    print(' ', at, kind, 'on walls', on, 'in open face area', round(f.area, 1) if f else None)

# per-door two-side check (closed faces adjacent to door opening)
print('door sides:')
for at, w, kind, d in b.doors:
    ax, ay = b.to_xy(at)
    dx, dy = d[0]*b.C - d[1]*b.S, d[0]*b.S + d[1]*b.C
    n = math.hypot(dx, dy); dx, dy = dx/n, dy/n
    nx, ny = -dy, dx
    sides = []
    for sgn in (-1, 1):
        q = Point(ax + nx*sgn*0.3, ay + ny*sgn*0.3)
        hit = [f for f in b.closed if f.contains(q)]
        if hit:
            f = max(hit, key=lambda f: f.area)
            lab = [ (t,u) for a2,t,u in b.labels if f.contains(Point(b.to_xy(a2))) ]
            sides.append(lab[0] if lab else ('?','?'))
        else:
            sides.append(('core/outside', None))
    print(' ', at, kind, sides)

# room counts
from collections import Counter
cnt = {}
for at, typ, unit in b.labels:
    if unit is not None:
        cnt.setdefault(unit, Counter())[typ] += 1
print('room counts:', {k: dict(v) for k, v in cnt.items()})
print('nets:', {k: round(v,1) for k,v in sorted(b.nets.items())})

json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('wrote layout.json:', len(out['walls']), 'walls,', len(out['labels']), 'labels,', len(out['doors']), 'doors')
