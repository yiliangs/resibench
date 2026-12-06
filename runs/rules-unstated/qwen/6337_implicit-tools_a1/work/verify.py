import json, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]
U = np.array([0.823, -0.568]); V = np.array([0.568, 0.823])
def st(p):
    p = np.array(p); return (float(p@U), float(p@V))

L = json.load(open('/home/agent/work/layout.json'))
fac = L['facade']
bands = [OUT.difference(OUT.buffer(-fac))]
for w in L['walls']:
    if w['thickness'] > 0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
obs = unary_union(bands + CORES)
free = OUT.difference(obs)
zero = [LineString(w['path']) for w in L['walls'] if w['thickness'] == 0]
faces = list(polygonize(unary_union([free.boundary] + zero))) if zero else \
        (list(free.geoms) if free.geom_type == 'MultiPolygon' else [free])
faces = [f for f in faces if f.area > 0.005]

assign = {}
for l in L['labels']:
    p = Point(l['at'])
    hit = [i for i, f in enumerate(faces) if f.contains(p)]
    if not hit:
        print("LABEL NOT IN ANY FACE:", l)
        continue
    i = hit[0]
    if i in assign:
        print("TWO LABELS IN FACE", i, assign[i], l)
    assign[i] = l
unl = [(i, round(f.area, 2), st([f.representative_point().x, f.representative_point().y])) for i, f in enumerate(faces) if i not in assign]
print("unlabeled faces:", unl)
cov = 1 - sum(faces[i].area for i, *_ in unl) / OUT.area
print("coverage %.4f" % cov)

tot = {}
for i, l in assign.items():
    u = l.get('unit')
    tot.setdefault(u, 0)
    tot[u] += faces[i].area
print("unit nets:", {k: round(v, 1) for k, v in sorted(tot.items(), key=lambda kv: (kv[0] is None, kv[0]))})
print("targets:", {p['unit_index']: p['net_area'] for p in D['programme']})
for i, l in sorted(assign.items()):
    print(i, round(faces[i].area, 2), l['type'], l.get('unit'), st([faces[i].representative_point().x, faces[i].representative_point().y]))

# door connectivity
def door_rect(d):
    p = np.array(d['at'])
    best = None
    for w in L['walls']:
        ls = LineString(w['path'])
        if ls.distance(Point(p)) < 0.12:
            q = ls.interpolate(ls.project(Point(p)))
            tang = np.array(ls.coords[min(1, len(ls.coords)-1)]) - np.array(ls.coords[0])
            tang = tang / np.linalg.norm(tang)
            best = (tang, w['thickness'])
            break
    if best is None:
        return None
    tang, th = best
    n = np.array([-tang[1], tang[0]])
    w2, t2 = d['width']/2, max(th, 0.2)/2 + 0.06
    c = p
    pts = [c - tang*w2 - n*t2, c + tang*w2 - n*t2, c + tang*w2 + n*t2, c - tang*w2 + n*t2]
    return Polygon(pts)

nodes = list(range(len(faces))) + ['core%d' % i for i in range(len(CORES))]
import collections
adj = collections.defaultdict(set)
for zl in zero:
    zb = zl.buffer(0.06)
    tt = [i for i, f in enumerate(faces) if f.intersects(zb)]
    for a in tt:
        for b in tt:
            if a != b:
                adj[a].add(b)
for d in L['doors']:
    r = door_rect(d)
    if r is None:
        print("DOOR NOT ON WALL:", d)
        continue
    touch = [i for i, f in enumerate(faces) if f.intersects(r)]
    touch += ['core%d' % i for i, c in enumerate(CORES) if c.intersects(r)]
    if len(touch) < 2:
        print("DOOR CONNECTS <2:", d, touch)
    for a in touch:
        for b in touch:
            if a != b:
                adj[a].add(b)
    d['_touch'] = touch
# reachability from public corridor / cores
pub = [i for i, l in assign.items() if l['type'] == 'corridor' and l.get('unit') is None]
seen = set(pub) | {'core%d' % i for i in range(len(CORES))}
stack = list(seen)
while stack:
    x = stack.pop()
    for y in adj[x]:
        if y not in seen:
            seen.add(y); stack.append(y)
for i, l in assign.items():
    if i not in seen:
        print("UNREACHABLE SPACE:", i, l)
# entrance doors per unit
for u in range(D['units']):
    ent = [d for d in L['doors'] if d['kind'] == 'entrance' and any(assign.get(t, {}).get('unit') == u for t in d.get('_touch', []))]
    print("unit", u, "entrance doors:", len(ent))
json.dump([{ "i": i, "area": faces[i].area, "label": assign.get(i)} for i in range(len(faces))], open('/home/agent/work/faces_lab.json', 'w'))
