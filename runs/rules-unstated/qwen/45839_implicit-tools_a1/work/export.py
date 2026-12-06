import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import ab2xy, xy2ab, OUT, CORES
import build as B

# label the stair door niche so the stair door joins two labelled spaces
walls_xy, bands, fb, faces, assigned, tot, problems = B.analyse(False)
for i, f in enumerate(faces):
    if i not in assigned:
        p = f.representative_point()
        B.L.append((xy2ab(p.x, p.y), 'corridor', None))

R = lambda v: round(v, 2)


def rnd(p):
    x, y = ab2xy(*p)
    return [R(x), R(y)]


doc = {'facade': B.FACADE,
       'walls': [{'path': [rnd(p) for p in pts], 'thickness': t}
                 for pts, t in B.W],
       'labels': [{'at': rnd(ab), 'type': ty, **({'unit': un} if un is not None else {})}
                  for ab, ty, un in B.L],
       'doors': [{'at': rnd(ab), 'width': w, 'kind': k} for ab, w, k in B.D]}
json.dump(doc, open('/home/agent/work/layout.json', 'w'), indent=1)

# ---- re-validate using ONLY the rounded numbers that are in the file --------
d = json.load(open('/home/agent/work/layout.json'))
F = d['facade']
wb = []
for w in d['walls']:
    ls = LineString(w['path'])
    wb.append((ls, w['thickness'],
               ls.buffer(w['thickness'] / 2, cap_style=2, join_style=2)
               if w['thickness'] > 0 else None))
fband = OUT.difference(OUT.buffer(-F))
solid = unary_union([b for _, _, b in wb if b] + [fband] + CORES)
free = OUT.difference(solid)
fc = [g for g in (free.geoms if hasattr(free, 'geoms') else [free]) if g.area > 1e-9]

prob = []
for ls, t, b in wb:
    if b is None:
        continue
    if not OUT.contains(b):
        prob.append(('wall outside outline', w))
    for c in CORES:
        if b.intersection(c).area > 1e-6:
            prob.append(('wall overlaps core', ls.coords[0], t,
                         b.intersection(c).area))
    if t > 0.45:
        prob.append(('wall too thick', t))

asg = {}
for lb in d['labels']:
    p = Point(lb['at'])
    hit = [i for i, f in enumerate(fc) if f.contains(p)]
    if len(hit) != 1:
        prob.append(('label', lb, hit))
        continue
    if hit[0] in asg:
        prob.append(('dup', lb))
    asg[hit[0]] = (lb['type'], lb.get('unit'))

graph = {i: set() for i in range(len(fc))}
for dr in d['doors']:
    cx, cy = dr['at']
    best = None
    for ls, t, b in wb:
        if b is None:
            continue
        dd = ls.distance(Point(cx, cy))
        if best is None or dd < best[0]:
            best = (dd, ls, t)
    dd, ls, t = best
    if dd > 0.02:
        prob.append(('door off centreline', dr, dd))
    s = ls.project(Point(cx, cy))
    p0 = ls.interpolate(max(0, s - .01)); p1 = ls.interpolate(min(ls.length, s + .01))
    tx, ty = p1.x - p0.x, p1.y - p0.y
    n = math.hypot(tx, ty); tx, ty = tx / n, ty / n
    nx, ny = -ty, tx
    touch = set()
    for sg in (1, -1):
        for f in (-.4, 0, .4):
            q = Point(cx + nx * sg * (t / 2 + .03) + tx * f * dr['width'],
                      cy + ny * sg * (t / 2 + .03) + ty * f * dr['width'])
            for i, f2 in enumerate(fc):
                if f2.contains(q):
                    touch.add(i)
    if len(touch) < 2:
        prob.append(('door bridges <2', dr, sorted(touch)))
    lab = [i for i in touch if i in asg]
    if len(lab) < 2:
        prob.append(('door not between 2 labelled spaces', dr))
    for i in touch:
        for j in touch:
            if i != j:
                graph[i].add(j)

start = [i for i, (ty, un) in asg.items() if un is None and ty == 'corridor']
seen = set(start); st = list(start)
while st:
    u = st.pop()
    for v in graph[u]:
        if v not in seen:
            seen.add(v); st.append(v)
for i, (ty, un) in asg.items():
    if i not in seen:
        prob.append(('unreachable', ty, un))

net = {0: 0., 1: 0., None: 0.}; bal = {0: 0., 1: 0.}
cnt = {0: [], 1: []}
for i, f in enumerate(fc):
    if i not in asg:
        continue
    ty, un = asg[i]
    if ty == 'balcony':
        bal[un] += f.area
    else:
        net[un] += f.area
    if un is not None:
        cnt[un].append(ty)
unlab = sum(f.area for i, f in enumerate(fc) if i not in asg)
print('ROUNDED-GEOMETRY CHECK')
print(' net u0 %.2f (88)  u1 %.2f (97)  public %.2f' % (net[0], net[1], net[None]))
print(' balconies', {k: round(v, 2) for k, v in bal.items()})
for u in (0, 1):
    c = cnt[u]
    print(' unit%d convention %.1f' % (u, c.count('living') + c.count('bedroom')
                                       + .5 * c.count('kitchen')))
print(' coverage %.2f%%  (unlabelled %.3f m2)' % (100 * (1 - unlab / OUT.area), unlab))
print(' max wall t', max(w['thickness'] for w in d['walls']), 'facade', F)
print(' PROBLEMS:', prob if prob else 'none')
