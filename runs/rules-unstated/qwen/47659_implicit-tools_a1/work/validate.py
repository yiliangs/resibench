import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
import build

d = json.load(open('/home/agent/work/layout.json'))
ol = Polygon(build.outline)
F = d['facade']
inner = ol.buffer(-F)
walls, zero = [], []
for w in d['walls']:
    ls = LineString(w['path'])
    if w['thickness'] == 0:
        zero.append(ls)
    else:
        assert w['thickness'] <= 0.45
        walls.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
cores = [Polygon(build.elev), Polygon(build.stair)]
free = inner.difference(unary_union(walls + cores))
polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
for zl in zero:
    nxt = []
    for p in polys:
        if zl.intersects(p):
            nxt.extend(g for g in split(p, zl).geoms if g.geom_type == 'Polygon')
        else:
            nxt.append(p)
    polys = nxt

def space_of(pt):
    hits = [i for i, p in enumerate(polys) if p.covers(Point(pt))]
    return hits[0] if len(hits) == 1 else None

labels = d['labels']
net = {}
used = set()
for lab in labels:
    i = space_of(lab['at'])
    assert i is not None, ('label not in unique space', lab)
    used.add(i)
    if 'unit' in lab and lab['type'] != 'balcony':
        net[lab['unit']] = net.get(lab['unit'], 0) + polys[i].area
print('net', {k: round(v, 2) for k, v in net.items()})
cov = unary_union([polys[i] for i in used] + walls + cores + [ol.difference(inner)]).intersection(ol).area
print('coverage %.4f' % (cov/ol.area))
assert cov/ol.area >= 0.95

# room-count check
from collections import defaultdict
cnt = defaultdict(lambda: defaultdict(int))
for lab in labels:
    if 'unit' in lab:
        cnt[lab['unit']][lab['type']] += 1
for u, c in cnt.items():
    rooms = c['living'] + c['bedroom'] + 0.5*c['kitchen']
    print('unit', u, dict(c), 'rooms=', rooms)

# door connectivity
for dr in d['doors']:
    px = Point(dr['at'])
    onwall = any(LineString(w['path']).distance(px) < 0.03 for w in d['walls'] if w['thickness'] > 0)
    assert onwall, ('door not on wall', dr)
print('all doors on walls; OK')
