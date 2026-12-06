import json
from collections import defaultdict
import shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from geom import INP

out = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(INP['outline'])
cores = [Polygon(c['polygon']) for c in INP['cores']]
core_union = unary_union(cores)
fb = outline.difference(outline.buffer(-out['facade']))
half = unary_union([LineString(w['path']).buffer(w['thickness'] / 2, cap_style=2)
                    for w in out['walls'] if w['thickness'] > 0])

lines = [LineString(outline.exterior.coords)] + [LineString(c.exterior.coords) for c in cores]
lines += [LineString(w['path']) for w in out['walls']]
merged = unary_union(lines)
merged = shapely.set_precision(merged, 0.02)
faces = list(polygonize(merged))

labs = out['labels']
rooms = []
unlabeled = []
for f in faces:
    rp = f.representative_point()
    if core_union.contains(rp) or not outline.contains(rp):
        continue
    net = f.difference(fb).difference(half).area
    lab = next((l for l in labs if f.contains(Point(l['at']))), None)
    if lab:
        rooms.append((lab, net, f))
    elif net > 0.1:
        unlabeled.append((round(net, 2), tuple(round(v, 2) for v in rp.coords[0])))

byunit = defaultdict(float)
types = defaultdict(list)
for lab, net, f in rooms:
    byunit[lab.get('unit')] += net
    types[lab.get('unit')].append((lab['type'], round(net, 2)))
print('rooms', len(rooms), 'unlabeled>0.1', unlabeled)
for u in sorted(types, key=lambda x: (x is None, x)):
    print(' unit', u, 'net', round(byunit[u], 2), sorted(types[u]))

# door connectivity across faces
def adj(p):
    return [lab for lab, net, f in rooms if f.distance(p) < 0.07]
print('--- doors ---')
bad = 0
for dr in out['doors']:
    p = Point(dr['at'])
    a = adj(p)
    near_core = any(c.distance(p) < 0.25 for c in cores)
    ok = len(a) >= 2 or (dr['kind'] == 'entrance' and len(a) >= 1 and near_core)
    if not ok:
        bad += 1
        print('  CHK', dr['kind'], dr['at'], [(x.get('unit'), x['type']) for x in a])
print('door problems:', bad)
cov = unary_union([f for _, _, f in rooms] + [core_union, fb, half]).intersection(outline).area / outline.area
print('coverage %', round(cov * 100, 2))
