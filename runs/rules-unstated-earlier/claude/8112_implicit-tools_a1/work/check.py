import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
P = json.load(open('input.json')); Lj = json.load(open('layout.json'))
out = Polygon(P['outline'])
inner = out.buffer(-Lj['facade'], join_style=2)
cores = unary_union([Polygon(c['polygon']) for c in P['cores']])
wg = []; zl = []
for wl in Lj['walls']:
    ls = LineString(wl['path'])
    if wl['thickness'] > 0: wg.append(ls.buffer(wl['thickness']/2, cap_style=2, join_style=2))
    else: zl.append(ls.buffer(0.002, cap_style=2))
solid = unary_union(wg + [cores])
free = inner.difference(solid).difference(unary_union(zl))
comps = list(free.geoms) if hasattr(free, 'geoms') else [free]
a = math.atan2(0.8,0.6); C,S = math.cos(a), math.sin(a)
loc = lambda p: (round(p[0]*C+p[1]*S,2), round(-p[0]*S+p[1]*C,2))
units = {}
used = set()
for i, c in enumerate(comps):
    labs = [l for l in Lj['labels'] if c.contains(Point(l['at']))]
    if c.area < 0.05: continue
    if len(labs) != 1:
        print('COMP', i, round(c.area,2), loc(c.representative_point().coords[0]), [ (l['type'], l.get('unit')) for l in labs])
    for l in labs:
        used.add(id(l))
        if l['type'] != 'balcony' and 'unit' in l:
            units.setdefault(l['unit'], []).append((l['type'], round(c.area,2)))
        print(l.get('unit'), l['type'], round(c.area,2))
for l in Lj['labels']:
    if id(l) not in used: print('LABEL UNUSED', l, loc(l['at']))
for u in sorted(units):
    tot = sum(x[1] for x in units[u])
    print(u, round(tot,2), 'target', P['programme'][u]['net_area'])
# doors: spaces on both sides
def space_at(p):
    for i,c in enumerate(comps):
        if c.distance(Point(p)) < 0.02:
            labs = [l for l in Lj['labels'] if c.contains(Point(l['at']))]
            return (labs[0]['type'], labs[0].get('unit')) if labs else ('?',)
    return None
for dd in Lj['doors']:
    p = dd['at']
    # find wall containing
    best = None
    for wl in Lj['walls']:
        pts = wl['path']
        for q0, q1 in zip(pts, pts[1:]):
            ls = LineString([q0,q1]); dist = ls.distance(Point(p))
            if dist < 0.03 and wl['thickness']>0: best = (q0,q1,wl['thickness'])
    if not best: print('DOOR NOT IN WALL', dd, loc(p)); continue
    q0,q1,t = best
    dx,dy = q1[0]-q0[0], q1[1]-q0[1]; n = math.hypot(dx,dy); dx/=n; dy/=n
    res = []
    for s in (-1,1):
        for along in (-dd['width']/2+0.02, dd['width']/2-0.02):
            pp = (p[0]+dx*along - s*dy*(t/2+0.05), p[1]+dy*along + s*dx*(t/2+0.05))
            res.append(space_at(pp))
    print('door', dd['kind'], loc(p), res)
