import json, math, sys
from geo import D, to_local, to_global
from emu import evaluate
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
OUT = Polygon([to_local(p) for p in D['outline']])
def lpoly(pg):
    if isinstance(pg, dict): return {'exterior':[to_local(p) for p in pg['exterior']], 'holes':[[to_local(p) for p in h] for h in pg['holes']]}
    return [to_local(p) for p in pg]
DL = dict(D); DL['outline'] = [to_local(p) for p in D['outline']]
DL['cores'] = [{'type':c['type'], 'polygon':lpoly(c['polygon'])} for c in D['cores']]
F = float(__import__("os").environ.get("FAC","0.3"))
def vint(x):
    g = OUT.intersection(LineString([(x, 0), (x, 60)]))
    ys = [c[1] for c in (g.coords if g.geom_type=='LineString' else [cc for gg in g.geoms for cc in gg.coords])]
    return min(ys), max(ys)
def hint(y):
    g = OUT.intersection(LineString([(-40, y), (40, y)]))
    xs = [c[0] for c in (g.coords if g.geom_type=='LineString' else [cc for gg in g.geoms for cc in gg.coords])]
    return min(xs), max(xs)
def S(x): return round(vint(x)[0] + 0.15, 3)
def N(x): return round(vint(x)[1] - 0.15, 3)
def E(y): return round(hint(y)[1] - 0.15, 3)
def Wx(y): return round(hint(y)[0] + 0.15, 3)
walls, labels, doors = [], [], []
def wall(path, t=0.12): walls.append({'path': [list(p) for p in path], 'thickness': t})
def lab(x, y, typ, unit=None):
    d = {'at': [x, y], 'type': typ}
    if unit is not None: d['unit'] = unit
    labels.append(d)
def door(x, y, w=0.8, kind='room'): doors.append({'at': [x, y], 'width': w, 'kind': kind})
DM = 0.25  # demising
exec(open(sys.argv[1] if len(sys.argv) > 1 else 'plan.py').read())
L = {'facade': F, 'walls': walls, 'labels': labels, 'doors': doors}
res, Wu, ua = evaluate(DL, L)
# endpoint check
band = OUT.difference(OUT.buffer(-F, join_style=2))
for i, w in enumerate(walls):
    if w['thickness'] == 0: continue
    others = unary_union([LineString(o['path']).buffer(o['thickness']/2+0.001, cap_style=2, join_style=2) for j, o in enumerate(walls) if j != i and o['thickness'] > 0] + [band.buffer(0.001)])
    for p in (w['path'][0], w['path'][-1]):
        if not others.contains(Point(p)) and w['path'][0] != w['path'][-1]:
            print('LOOSE END', w['path'], p)
# rooms list
for l, p in res:
    print(l['type'], l.get('unit'), round(p.area, 1))
json.dump({'L': L}, open('local.json', 'w'))
# global
def g(p): q = to_global(p); return [round(q[0], 2), round(q[1], 2)]
G = {'facade': F,
     'walls': [{'path': [g(p) for p in w['path']], 'thickness': w['thickness']} for w in walls],
     'labels': [dict(l, at=g(l['at'])) for l in labels],
     'doors': [dict(d, at=g(d['at'])) for d in doors]}
json.dump(G, open('layout.json', 'w'))
# render
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(28, 9))
ax.fill(*OUT.exterior.xy, color='#ddd')
cols = ['#f9c', '#9cf', '#cf9', '#fc9', '#c9f', '#9fc']
for l, p in res:
    c = cols[l['unit']] if 'unit' in l else '#fff'
    for pp in (p.geoms if hasattr(p, 'geoms') else [p]):
        ax.fill(*pp.exterior.xy, color=c)
    rp = p.representative_point()
    ax.text(rp.x, rp.y, f"{l['type'][:4]}{l.get('unit','')}\n{p.area:.1f}", ha='center', va='center', fontsize=7)
for c in DL['cores']:
    pg = c['polygon']; ex = pg['exterior'] if isinstance(pg, dict) else pg
    ax.fill(*zip(*ex), color='#888')
for d in doors:
    ax.plot(*d['at'], 'o', color='red' if d['kind']=='entrance' else 'blue', ms=4)
ax.set_aspect('equal'); ax.set_xlim(-27, 31); ax.set_ylim(23.5, 39.5)
ax.grid(True, lw=0.3); ax.set_xticks(range(-27, 31, 1))
plt.tight_layout(); plt.savefig('plan.png', dpi=60)
