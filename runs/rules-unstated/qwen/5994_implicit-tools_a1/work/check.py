import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline'])

def core_poly(c):
    p = c['polygon']
    return Polygon(p['exterior'], p.get('holes', [])) if isinstance(p, dict) else Polygon(p)
CORES = [core_poly(c) for c in D['cores']]
core_u = unary_union(CORES)

fac = L['facade']
inner = OUT.buffer(-fac, join_style=2)
fband = OUT.difference(inner)

bands = []
for w in L['walls']:
    th = w['thickness']
    assert 0 <= th <= 0.45, w
    if th > 0:
        bands.append(LineString(w['path']).buffer(th/2, cap_style=2, join_style=2))
assert fac <= 0.45
wu = unary_union(bands)
free = inner.difference(wu).difference(core_u)
faces = [g for g in (free.geoms if free.geom_type != 'Polygon' else [free]) if g.geom_type == 'Polygon' and g.area > 0.02]

# labels
labs = L['labels']
assign = {}
for i, f in enumerate(faces):
    hit = [l for l in labs if f.contains(Point(l['at']))]
    if len(hit) != 1:
        print('LABEL ISSUE face', i, round(f.area, 2), len(hit))
    assign[i] = hit[0] if hit else None
unlabelled = [i for i, f in enumerate(faces) if assign[i] is None]
print('faces', len(faces), 'unlabelled', [(round(faces[i].area, 2)) for i in unlabelled])

targets = {p['unit_index']: p for p in D['programme']}
ua = {}
counts = {}
for i, f in enumerate(faces):
    l = assign[i]
    if not l or 'unit' not in l: continue
    u = l['unit']
    ua[u] = ua.get(u, 0) + f.area
    c = counts.setdefault(u, {})
    c[l['type']] = c.get(l['type'], 0) + 1
print('=== NET AREA / ROOM COUNT ===')
ok = True
for u, p in targets.items():
    a = ua.get(u, 0)
    c = counts.get(u, {})
    rooms = c.get('living', 0) + c.get('bedroom', 0) + 0.5 * c.get('kitchen', 0)
    dev = 100 * (a - p['net_area']) / p['net_area']
    flag = '' if abs(dev) <= 6 and rooms == p['rooms'] else '  <<<'
    if flag: ok = False
    print('unit %d net %6.1f / %3d (%+4.1f%%)  rooms %.1f / %.1f  %s%s' % (u, a, p['net_area'], dev, rooms, p['rooms'], c, flag))

labelled = sum(f.area for i, f in enumerate(faces) if assign[i])
covered = labelled + core_u.intersection(OUT).area + wu.intersection(OUT).area + fband.area
# true coverage = union of everything drawn
allu = unary_union([f for i, f in enumerate(faces) if assign[i]] + [core_u, wu, fband]).intersection(OUT)
print('coverage (union) %.2f%%   unused %.2f m2' % (100 * allu.area / OUT.area, OUT.area - allu.area))

# daylight: living/bedroom must touch facade
print('=== DAYLIGHT ===')
for i, f in enumerate(faces):
    l = assign[i]
    if not l or l['type'] not in ('living', 'bedroom'): continue
    d = f.distance(OUT.boundary)
    if d > fac + 0.05:
        print('NO FACADE:', l, round(f.area, 1), round(d, 2))

# doors on walls
print('=== DOORS ===')
wl = [(LineString(w['path']), w['thickness']) for w in L['walls']]
bad = 0
for d in L['doors']:
    pt = Point(d['at'])
    near = [(ls, th) for ls, th in wl if ls.distance(pt) <= th/2 + 0.02]
    if not near:
        print('door not in wall', d); bad += 1
print('doors', len(L['doors']), 'bad', bad)
ent = [d for d in L['doors'] if d['kind'] == 'entrance']
print('entrances', len(ent))

# render with doors
fig, ax = plt.subplots(figsize=(12, 14))
xx, yy = OUT.exterior.xy
ax.fill(xx, yy, color='0.95'); ax.plot(xx, yy, 'k-', lw=2)
for g in (fband.geoms if fband.geom_type == 'MultiPolygon' else [fband]):
    gx, gy = g.exterior.xy; ax.fill(gx, gy, color='0.45')
for b in bands:
    for g in (b.geoms if b.geom_type == 'MultiPolygon' else [b]):
        gx, gy = g.exterior.xy; ax.fill(gx, gy, color='0.25')
for c in CORES:
    gx, gy = c.exterior.xy; ax.fill(gx, gy, color='0.6')
    for h in c.interiors:
        hx, hy = h.xy; ax.fill(hx, hy, color='white')
colors = {0: '#f4a261', 1: '#e76f51', 2: '#2a9d8f', 3: '#8ab17d', 4: '#e9c46a', 5: '#6d9dc5'}
for i, f in enumerate(faces):
    l = assign[i]
    col = 'white' if not l else ('#bbbbbb' if 'unit' not in l else colors[l['unit']])
    gx, gy = f.exterior.xy; ax.fill(gx, gy, color=col, alpha=0.6)
    rp = f.representative_point()
    if l: ax.text(rp.x, rp.y, '%s\n%.1f' % (l['type'][:4], f.area), ha='center', va='center', fontsize=6)
for d in L['doors']:
    x, y = d['at']
    ax.plot([x], [y], 'o', ms=4, color='red' if d['kind'] == 'entrance' else 'blue')
ax.set_aspect('equal'); ax.set_xlim(-2, 40); ax.set_ylim(-2, 46)
fig.savefig('/home/agent/work/final.png', dpi=120)
print('rendered final.png')
