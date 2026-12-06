import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import design4 as d

P = dict(d.P)
walls = d.walls_of(P)
labels = d.labels_of(P)
doors = d.doors_of(P)
# nudge bedroom1 door clear of the hall1 east wall junction
doors = [((14.70, 6.81), 0.85, 'room') if abs(pt[0]-14.80) < 1e-9 and abs(pt[1]-6.81) < 1e-9 else (pt, w, k)
         for (pt, w, k) in doors]

def r2(x): return round(float(x), 2)

out = {
    'facade': P['F'],
    'walls': [{'path': [[r2(x), r2(y)] for x, y in d.W(pts)], 'thickness': th} for pts, th in walls],
    'labels': [{'at': [r2(x), r2(y)], 'type': t, **({'unit': un} if un is not None else {})} for (x, y), t, un in [(tuple(d.W([pt])[0]), t, un) for pt, t, un in labels]],
    'doors': [{'at': [r2(x), r2(y)], 'width': w, 'kind': k} for (x, y), w, k in [(tuple(d.W([pt])[0]), w, k) for pt, w, k in doors]],
}
with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(out, f)

# ---------- validate the rounded world JSON ----------
data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUTL = d.OUTL
COREL = d.COREL
j = json.load(open('/home/agent/work/layout.json'))
F = j['facade']
wl = [(d.L(w['path']), w['thickness']) for w in j['walls']]
ll = [(tuple(d.L([l['at']])[0]), l['type'], l.get('unit')) for l in j['labels']]
dl = [(tuple(d.L([x['at']])[0]), x['width'], x['kind']) for x in j['doors']]

inner = OUTL.buffer(-F, join_style=2)
bands = [LineString(pts).buffer(th/2, cap_style=2) for pts, th in wl if th > 0]
solid = unary_union([COREL] + bands)
rem = inner.difference(solid)
faces = [g for g in (rem.geoms if rem.geom_type == 'MultiPolygon' else [rem]) if g.area > 0.02]
zero = unary_union([LineString(pts) for pts, th in wl if th == 0])
zlines = list(zero.geoms) if zero.geom_type == 'MultiLineString' else [zero]
nf = []
for g in faces:
    if g.intersects(zero):
        cells = list(polygonize(unary_union([g.exterior] + zlines)))
        keep = [c for c in cells if g.covers(c.representative_point()) and c.area > 0.02]
        nf.extend(keep if keep else [g])
    else:
        nf.append(g)
faces = nf
assign = {}
problems = []
for pt, typ, un in ll:
    hit = [k for k, g in enumerate(faces) if g.covers(Point(pt))]
    if len(hit) != 1:
        problems.append(('label', pt, typ, un, len(hit)))
    elif hit[0] in assign:
        problems.append(('double-label', pt, typ, un))
    else:
        assign[hit[0]] = (typ, un)
areas = {}
for k, (typ, un) in assign.items():
    areas[(typ, un)] = areas.get((typ, un), 0) + faces[k].area
net0 = sum(a for (t, un), a in areas.items() if un == 0 and t != 'balcony')
net1 = sum(a for (t, un), a in areas.items() if un == 1 and t != 'balcony')
labeled = unary_union([faces[k] for k in assign])
covered = unary_union([labeled, solid, OUTL.difference(inner)]).intersection(OUTL)
cov = covered.area / OUTL.area
print('VALIDATION OF ROUNDED layout.json')
for (t, un), a in sorted(areas.items(), key=lambda x: (str(x[0][1]), x[0][0])):
    print(f'  {t:10s} u{un}  {a:6.2f}')
print(f'NET0 {net0:.2f}/82  NET1 {net1:.2f}/70  coverage {cov*100:.2f}%  faces {len(faces)} labeled {len(assign)}')
for k, g in enumerate(faces):
    if k not in assign and g.area > 0.05:
        print('  UNLABELED', round(g.area, 3))
# door checks
def face_at(pt):
    for k, g in enumerate(faces):
        if g.covers(Point(pt)):
            return k
    return None
for pt, wid, kind in dl:
    pt = np.array(pt)
    ok = False
    for pts, th in wl:
        if th <= 0: continue
        ls = LineString(pts)
        if ls.distance(Point(pt)) < 0.03:
            seg = np.array(pts)
            for i in range(len(seg)-1):
                l = LineString([seg[i], seg[i+1]])
                if l.distance(Point(pt)) < 0.03:
                    dd = seg[i+1]-seg[i]; dd /= np.linalg.norm(dd)
                    nn = np.array([-dd[1], dd[0]])
                    off = th/2 + 0.03
                    k1 = face_at(pt+off*nn); k2 = face_at(pt-off*nn)
                    n1 = assign.get(k1, ('CORE', None)) if k1 is not None else ('?', None)
                    n2 = assign.get(k2, ('CORE', None)) if k2 is not None else ('?', None)
                    print(f'  door {kind:8s} {wid} {n1} <-> {n2}')
                    ok = True
                    break
        if ok: break
    if not ok:
        problems.append(('door-not-on-wall', tuple(pt)))
for pr in problems:
    print('  PROBLEM', pr)
print('problems:', len(problems))
