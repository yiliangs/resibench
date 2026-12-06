import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import layout as L

P = L.P
walls_uv, labels_uv, doors_uv = L.build(P)
outline = Polygon(L.OUTLINE)
core = Polygon(L.CORE_EXT, [L.CORE_HOLE])
f = P['facade']
inner = outline.buffer(-f, join_style=2)

def clip_line(path):
    g = LineString(path).intersection(outline)
    if g.is_empty:
        return None
    if g.geom_type == 'LineString':
        return [list(c) for c in g.coords]
    parts = [x for x in g.geoms if x.geom_type == 'LineString' and x.length > 0.02]
    return parts

walls = []
for w in walls_uv:
    c = clip_line(w['path'])
    if c is None:
        continue
    if isinstance(c[0][0], (int, float)):
        walls.append({"path": [[round(x, 2), round(y, 2)] for x, y in c], "thickness": w['thickness']})
    else:
        for seg in c:
            walls.append({"path": [[round(x, 2), round(y, 2)] for x, y in seg], "thickness": w['thickness']})

labels = [{"at": list(L.uv2xy(u, v)), "type": t, **({"unit": un} if un is not None else {})}
          for (u, v, t, un) in labels_uv]

def wall_polys(ws):
    return unary_union([LineString(w['path']).buffer((w['thickness'] or 0.002) / 2, cap_style=2, join_style=2) for w in ws])

def partition(ws):
    free = inner.difference(core).difference(wall_polys(ws))
    return list(free.geoms)

base = partition(walls)
lbl = {}
for li, lab in enumerate(labels):
    for i, p in enumerate(base):
        if p.contains(Point(lab['at'])):
            lbl[i] = li
            break

def space_of(pt, polys):
    for i, p in enumerate(polys):
        if p.contains(Point(pt)):
            return i
    return None

# snap doors onto nearest wall centreline
doors = []
for (u, v, w, kind) in doors_uv:
    pt = L.uv2xy(u, v)
    best, bd = None, 1e9
    for wl in walls:
        if wl['thickness'] == 0:
            continue
        ls = LineString(wl['path'])
        d = ls.distance(Point(pt))
        if d < bd:
            bd, best = d, ls
    q = best.interpolate(best.project(Point(pt)))
    doors.append({"at": [round(q.x, 2), round(q.y, 2)], "width": w, "kind": kind, "_ls": best})

# verify each door connects two labelled spaces when its opening is cut
report = []
for d in doors:
    ls = d['_ls']
    pt = Point(d['at'])
    s = ls.project(pt)
    eps = 0.02
    p0 = ls.interpolate(max(0, s - eps)); p1 = ls.interpolate(min(ls.length, s + eps))
    dx, dy = p1.x - p0.x, p1.y - p0.y
    n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    nx, ny = -dy, dx
    # find wall thickness at this location
    t = max(w['thickness'] for w in walls if w['thickness'] > 0 and LineString(w['path']).distance(pt) < 0.03)
    off = t / 2 + 0.06
    a = (pt.x + nx * off, pt.y + ny * off)
    b = (pt.x - nx * off, pt.y - ny * off)
    ia, ib = space_of(a, base), space_of(b, base)
    la = labels[lbl[ia]]['type'] + str(labels[lbl[ia]].get('unit', '')) if ia in lbl else '?'
    lb = labels[lbl[ib]]['type'] + str(labels[lbl[ib]].get('unit', '')) if ib in lbl else '?'
    # cut opening
    hw = d['width'] / 2
    c0 = ls.interpolate(max(0, s - hw)); c1 = ls.interpolate(min(ls.length, s + hw))
    ang = math.atan2(dy, dx)
    opening = box(-hw, -(t / 2 + 0.05), hw, t / 2 + 0.05)
    from shapely import affinity
    opening = affinity.rotate(opening, ang, origin=(0, 0), use_radians=True)
    opening = affinity.translate(opening, pt.x, pt.y)
    cut = inner.difference(core).difference(wall_polys(walls).difference(opening))
    ca = space_of(a, list(cut.geoms)); cb = space_of(b, list(cut.geoms))
    ok = ca is not None and ca == cb
    report.append((d['kind'], la, lb, round(d['at'][0], 2), round(d['at'][1], 2), ok))

for r in report:
    print(r)

# reachability graph
n = len(base)
adj = {i: set() for i in range(n)}
for d in doors:
    ls = d['_ls']; pt = Point(d['at']); s = ls.project(pt)
    p0 = ls.interpolate(max(0, s - 0.02)); p1 = ls.interpolate(min(ls.length, s + 0.02))
    dx, dy = p1.x - p0.x, p1.y - p0.y
    nn = math.hypot(dx, dy); nx, ny = -dy / nn, dx / nn
    t = max(w['thickness'] for w in walls if w['thickness'] > 0 and LineString(w['path']).distance(pt) < 0.03)
    off = t / 2 + 0.06
    ia = space_of((pt.x + nx * off, pt.y + ny * off), base)
    ib = space_of((pt.x - nx * off, pt.y - ny * off), base)
    if ia is not None and ib is not None:
        adj[ia].add(ib); adj[ib].add(ia)
# open (zero-thickness) walls connect spaces too
for w in walls:
    if w['thickness'] == 0:
        ls = LineString(w['path'])
        for s in [0.25, 0.5, 0.75]:
            pt = ls.interpolate(s, normalized=True)
            p0 = ls.interpolate(max(0, ls.project(pt) - 0.02)); p1 = ls.interpolate(min(ls.length, ls.project(pt) + 0.02))
            dx, dy = p1.x - p0.x, p1.y - p0.y
            nn = math.hypot(dx, dy)
            if nn == 0: continue
            nx, ny = -dy / nn, dx / nn
            ia = space_of((pt.x + nx * 0.05, pt.y + ny * 0.05), base)
            ib = space_of((pt.x - nx * 0.05, pt.y - ny * 0.05), base)
            if ia is not None and ib is not None:
                adj[ia].add(ib); adj[ib].add(ia)

stair_door = doors[2]
ls = stair_door['_ls']; pt = Point(stair_door['at'])
p0 = ls.interpolate(ls.project(pt) - 0.02); p1 = ls.interpolate(ls.project(pt) + 0.02)
dx, dy = p1.x - p0.x, p1.y - p0.y
nn = math.hypot(dx, dy); nx, ny = -dy / nn, dx / nn
corr = space_of((pt.x - nx * 0.2, pt.y - ny * 0.2), base)
if corr is None:
    corr = space_of((pt.x + nx * 0.2, pt.y + ny * 0.2), base)
seen = {corr}; stack = [corr]
while stack:
    x = stack.pop()
    for y in adj[x]:
        if y not in seen:
            seen.add(y); stack.append(y)
print('reachable from public corridor:', sorted(labels[lbl[i]]['type'] + str(labels[lbl[i]].get('unit', '')) for i in seen if i in lbl))
unreach = [(round(base[i].area, 2), labels[lbl[i]] if i in lbl else 'UNLABELED') for i in range(n) if i not in seen and base[i].area > 0.05]
print('unreachable:', unreach)

for d in doors:
    del d['_ls']
out = {"facade": f, "walls": [{"path": w['path'], "thickness": w['thickness']} for w in walls],
       "labels": labels, "doors": doors}
with open('/home/agent/work/layout.json', 'w') as fp:
    json.dump(out, fp, separators=(',', ':'))
print('walls:', len(walls), 'labels:', len(labels), 'doors:', len(doors))
