import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
lay = json.load(open('/home/agent/work/layout.json'))
fac = lay['facade']
interior = outline.buffer(-fac, join_style=2)

wall_polys = []
zero_lines = []
for w in lay['walls']:
    ls = LineString(w['path'])
    t = w['thickness']
    if t == 0:
        zero_lines.append(ls)
    else:
        wall_polys.append(ls.buffer(t/2, cap_style=2, join_style=2))

# door cuts: rectangle along wall direction at point
def door_cut(d):
    p = Point(d['at'])
    # find wall containing point
    best = None
    for w in lay['walls']:
        ls = LineString(w['path'])
        if w['thickness'] == 0: continue
        dist = ls.distance(p)
        if dist < w['thickness']/2 + 0.02:
            if best is None or dist < best[0]:
                best = (dist, ls, w['thickness'])
    if best is None:
        print('DOOR NOT ON WALL', d); return None
    dist, ls, t = best
    s = ls.project(p)
    # tangent
    eps = 0.01
    a = ls.interpolate(max(0, s-eps)); b = ls.interpolate(min(ls.length, s+eps))
    ang = math.atan2(b.y-a.y, b.x-a.x)
    wdt = d['width']
    rect = box(-wdt/2, -(t/2+0.06), wdt/2, t/2+0.06)
    rect = affinity.rotate(rect, math.degrees(ang), origin=(0,0))
    rect = affinity.translate(rect, p.x, p.y)
    return rect

cuts = [door_cut(d) for d in lay['doors']]
cuts = [c for c in cuts if c]
barriers = unary_union(wall_polys + cores)
barriers = barriers.difference(unary_union(cuts))
free = interior.difference(barriers)
# zero thickness lines split spaces
for zl in zero_lines:
    free = free.difference(zl.buffer(0.005, cap_style=2))

parts = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
print('n spaces', len(parts))
labels = lay['labels']
assign = {}
for lb in labels:
    pt = Point(lb['at'])
    found = [i for i,g in enumerate(parts) if g.contains(pt)]
    if len(found)!=1:
        print('LABEL PROBLEM', lb, found)
    else:
        assign.setdefault(found[0], []).append(lb)
for i,g in enumerate(parts):
    if i not in assign and g.area > 0.3:
        print('UNLABELED space area %.2f at %s' % (g.area, g.representative_point()))
unit_area = {}
for i,lbs in assign.items():
    a = parts[i].area
    for lb in lbs:
        u = lb.get('unit')
        print('  %-10s unit=%s area=%.2f' % (lb['type'], u, a))
        if lb['type']!='balcony' and u is not None:
            unit_area[u] = unit_area.get(u,0)+a
print('UNIT NET AREAS:')
for pr in data['programme']:
    u=pr['unit_index']; got=unit_area.get(u,0)
    print(' unit %d target %.1f got %.2f  diff %+.2f (%+.1f%%)' % (u, pr['net_area'], got, got-pr['net_area'], 100*(got-pr['net_area'])/pr['net_area']))

# connectivity: passable = doors + zero-thickness adjacency
passable = interior.difference(unary_union(wall_polys+cores))
for zl in zero_lines:
    passable = passable.difference(zl.buffer(0.0001))
# doors already cut walls; zero lines open -> don't cut for circulation
passable2 = interior.difference(unary_union(wall_polys+cores).difference(unary_union(cuts)))
comps = list(passable2.geoms) if passable2.geom_type=='MultiPolygon' else [passable2]
print('circulation components:', len(comps))
for c in comps:
    us = set()
    for lb in labels:
        if c.contains(Point(lb['at'])):
            us.add((lb.get('unit'), lb['type']))
    print('  comp area %.1f units %s' % (c.area, sorted(us, key=str)))
