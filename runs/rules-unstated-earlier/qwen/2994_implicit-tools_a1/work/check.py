import json
import numpy as np
from shapely.geometry import Polygon, LineString, LinearRing, Point
from shapely.ops import unary_union
from shapely import affinity

ANG = 25.0
D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
rot = lambda g: affinity.rotate(g, -ANG, origin=(0, 0))
out = Polygon(D['outline'])
cores = [Polygon(c['polygon']) for c in D['cores']]
inner = out.buffer(-L['facade'], join_style=2)


def band(path, th):
    g = LinearRing(path) if path[0] == path[-1] and len(path) > 3 else LineString(path)
    return g.buffer(th / 2 + 1e-9, cap_style=2, join_style=2)


wb = [band(w['path'], w['thickness']) for w in L['walls'] if w['thickness'] > 0]
solid = unary_union(wb + cores)
free = inner.difference(solid)
comps = [g for g in (free.geoms if free.geom_type == 'MultiPolygon' else [free]) if g.area > 1e-5]
owner = {}
for l in L['labels']:
    p = Point(l['at'])
    hit = [i for i, c in enumerate(comps) if c.contains(p)]
    assert len(hit) == 1, (l, hit)
    owner[hit[0]] = l
unused = sum(c.area for i, c in enumerate(comps) if i not in owner)
print('spaces:', len(comps), 'labelled:', len(owner), 'unused area: %.3f' % unused)
print('slivers:', [(round(c.area, 4), [round(v, 2) for v in rot(c).bounds]) for i, c in enumerate(comps) if i not in owner])
print()
hab = {'living', 'bedroom', 'kitchen', 'dining'}
for i, c in enumerate(comps):
    if i not in owner:
        continue
    l = owner[i]
    r = rot(c)
    facade_contact = c.intersection(out.boundary.buffer(0.31)).length
    minx, miny, maxx, maxy = r.bounds
    print(f"{l['type']:10s} u{l.get('unit','-')} area {c.area:6.2f}  bbox {maxx-minx:5.2f} x {maxy-miny:5.2f}  facade {facade_contact:5.2f}"
          + ('   !! NO DAYLIGHT' if l['type'] in hab and facade_contact < 0.8 else ''))
print()
print('plate %.2f = facade %.2f + cores %.2f + walls %.2f + spaces %.2f' % (
    out.area, out.area - inner.area, unary_union(cores).intersection(inner).area,
    unary_union(wb).intersection(inner).difference(unary_union(cores)).area, free.area))
# programme check
for u in D['programme']:
    ls = [l for l in L['labels'] if l.get('unit') == u['unit_index']]
    n = sum(1 for l in ls if l['type'] in ('living', 'bedroom')) + 0.5 * sum(1 for l in ls if l['type'] == 'kitchen')
    print('unit', u['unit_index'], 'rooms', n, 'target', u['rooms'],
          'types', sorted(l['type'] for l in ls))
# door sanity
for d in L['doors']:
    p = Point(d['at'])
    ds = [(LineString(w['path']).distance(p), w['thickness']) for w in L['walls'] if w['thickness'] > 0]
    dd, th = min(ds)
    if dd > 0.02:
        print('door off centreline by %.3f' % dd, d)
print('doors:', len(L['doors']), 'entrances:', sum(1 for d in L['doors'] if d['kind'] == 'entrance'))
# wall ends must land in another wall band or in the facade band
fac = out.difference(inner)
for i, w in enumerate(L['walls']):
    if w['thickness'] <= 0:
        continue
    path = w['path']
    ends = [path[0], path[-1]] if path[0] != path[-1] else []
    for e in ends:
        p = Point(e)
        ok = fac.covers(p) or any(j != i and wb[j].covers(p) for j in range(len(wb)))
        if not ok:
            print('  dangling wall end', i, e, 'thickness', w['thickness'])
print('wall-end check done')
