import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from frame import d, toL

lay = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'layout.json'))
outline = Polygon(d['outline'])
F = lay['facade']
inner = outline.buffer(-F, join_style=2)
band = outline.difference(inner)
cores = []
for c in d['cores']:
    p = c['polygon']
    cores.append(Polygon(p['exterior'], p.get('holes', [])) if isinstance(p, dict) else Polygon(p))
coreU = unary_union(cores)
wpolys = []
zlines = []
for w in lay['walls']:
    ls = LineString(w['path'])
    if w['thickness'] == 0:
        zlines.append(ls)
    else:
        wpolys.append(ls.buffer(w['thickness'] / 2, cap_style=2, join_style=2))
wallU = unary_union(wpolys)
free = inner.difference(wallU).difference(coreU)
bnd = [g.exterior for g in getattr(free, 'geoms', [free])] + [i for g in getattr(free, 'geoms', [free]) for i in g.interiors]
cells = [p for p in polygonize(unary_union(bnd + zlines)) if free.contains(p.representative_point()) and p.area > 1e-4]
lab = {}
for i, l in enumerate(lay['labels']):
    pt = Point(l['at'])
    hit = [k for k, c in enumerate(cells) if c.contains(pt)]
    if not hit:
        print('LABEL NOT IN SPACE', l)
        continue
    if hit[0] in lab:
        print('DUPLICATE LABEL', l, lay['labels'][lab[hit[0]]])
    lab[hit[0]] = i
unl = [c for k, c in enumerate(cells) if k not in lab]
print('unlabelled area %.2f' % sum(c.area for c in unl), [(round(c.area, 2), toL(c.representative_point().coords[0])) for c in unl if c.area > 0.05])
units = {}
for k, i in lab.items():
    l = lay['labels'][i]
    units.setdefault(l.get('unit', 'pub'), []).append((l['type'], round(cells[k].area, 1)))
for u in sorted(units, key=str):
    rooms = units[u]
    net = sum(a for t, a in rooms if t != 'balcony')
    tgt = d['programme'][u]['net_area'] if u != 'pub' else 0
    print(u, 'net %.1f target %s' % (net, tgt), sorted(rooms))
cov = (sum(cells[k].area for k in lab) + coreU.area + wallU.union(band).area) / outline.area
print('coverage %.3f' % cov)
# doors
for dr in lay['doors']:
    pt = Point(dr['at'])
    if not wallU.union(band).buffer(1e-3).contains(pt):
        print('DOOR NOT IN WALL', dr)
    # find spaces on either side
    near = [lay['labels'][lab[k]].get('type') + str(lay['labels'][lab[k]].get('unit', 'P')) for k, c in enumerate(cells) if k in lab and c.distance(pt) < 0.25]
    if len(near) != 2:
        print('door adjacency', dr['at'], toL(dr['at']), near)
# plot
fig, ax = plt.subplots(figsize=(24, 9))
def L(g): return [toL(p) for p in g]
def fill(poly, **kw):
    for g in getattr(poly, 'geoms', [poly]):
        xs, ys = zip(*L(g.exterior.coords)); ax.fill(xs, ys, **kw)
fill(band, color='k')
fill(wallU, color='0.3')
fill(coreU, color='orange')
cols = {0: 'C0', 1: 'C1', 2: 'C2', 3: 'C3', 4: 'C4', 5: 'C5', 'pub': 'yellow'}
for k, c in enumerate(cells):
    if k in lab:
        l = lay['labels'][lab[k]]
        fill(c, color=cols[l.get('unit', 'pub')], alpha=0.35)
        x, y = toL(c.representative_point().coords[0])
        ax.text(x, y, '%s\n%.1f' % (l['type'][:4], c.area), ha='center', va='center', fontsize=7)
    else:
        fill(c, color='red')
for z in zlines:
    xs, ys = zip(*L(z.coords)); ax.plot(xs, ys, 'b:', lw=1)
for dr in lay['doors']:
    x, y = toL(dr['at']); ax.plot(x, y, 'm^' if dr['kind'] == 'entrance' else 'g.', ms=8)
ax.set_aspect('equal'); ax.set_xlim(-0.5, 56.6); ax.set_ylim(-0.5, 15.8)
plt.tight_layout(); plt.savefig('plan.png', dpi=70)
