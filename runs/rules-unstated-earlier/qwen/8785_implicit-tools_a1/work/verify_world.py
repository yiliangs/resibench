"""Verify layout.json directly in world coordinates, as the converter would."""
import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize

J = json.load(open('/home/agent/work/layout.json'))
DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])
CORES = []
for c in DATA['cores']:
    p = c['polygon']
    CORES.append(Polygon(p) if not isinstance(p, dict) else Polygon(p['exterior'], p['holes']))
CU = unary_union(CORES)
F = J['facade']
FAC = OUT.difference(OUT.buffer(-F, join_style=2))

bands, zero = [], []
for w in J['walls']:
    ls = LineString(w['path'])
    t = w['thickness']
    if t == 0:
        zero.append(ls)
    else:
        bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
solid = unary_union([FAC, CU] + bands)
free = OUT.difference(solid)
parts = list(free.geoms) if hasattr(free, 'geoms') else [free]
faces = []
for p in parts:
    if not zero:
        faces.append(p); continue
    lines = unary_union([p.boundary] + zero)
    for f in polygonize(lines):
        if p.contains(f.representative_point()):
            faces.append(f)
faces = [f for f in faces if f.area > 1e-6]

labels = []
for l in J['labels']:
    p = Point(l['at'])
    if solid.contains(p):
        print('!! label inside wall', l); continue
    f = next((f for f in faces if f.contains(p)), None)
    if f is None:
        print('!! label in no space', l); continue
    labels.append(dict(l, face=f, idx=id(f)))
seen = {}
for l in labels:
    seen.setdefault(l['idx'], []).append(l)
for k, v in seen.items():
    if len(v) > 1: print('!! several labels in one space', [(x['type'], x.get('unit')) for x in v])

net = {}
for l in labels:
    if 'unit' in l and l['type'] != 'balcony':
        net[l['unit']] = net.get(l['unit'], 0) + l['face'].area
print('--- net areas (world, rounded) ---')
for u, prog in enumerate(DATA['programme']):
    t = prog['net_area']
    print(f"  unit {u}: {net.get(u,0):7.2f} target {t} {100*(net.get(u,0)-t)/t:+.2f}%")
print('--- room mix ---')
for u, prog in enumerate(DATA['programme']):
    rs = [l['type'] for l in labels if l.get('unit') == u]
    n = rs.count('living') + rs.count('bedroom') + 0.5*rs.count('kitchen')
    ok = 'OK' if abs(n-prog['rooms']) < 1e-9 else 'MISMATCH'
    print(f"  unit {u}: {n} rooms (target {prog['rooms']}) {ok}  {sorted(rs)}")

print('--- geometry ---')
bad = 0
for w in J['walls']:
    ls = LineString(w['path'])
    b = ls.buffer(w['thickness']/2, cap_style=2, join_style=2) if w['thickness'] else ls
    if b.difference(OUT).area > 1e-6:
        print('  !! wall outside outline', w); bad += 1
    if b.intersection(CU).area > 1e-6:
        print('  !! wall over core', w, round(b.intersection(CU).area, 5)); bad += 1
print('  wall problems:', bad)
unlab = [f for f in faces if id(f) not in seen]
print('  unlabelled area', round(sum(f.area for f in unlab), 2), 'in', len(unlab), 'pieces')
print('  facade', F, 'plate', round(OUT.area, 2),
      'labelled', round(sum(l['face'].area for l in labels), 2))

print('--- doors ---')
links, probs = [], []
for d in J['doors']:
    p = Point(d['at'])
    hit = None
    for w in J['walls']:
        ls = LineString(w['path'])
        if ls.distance(p) <= max(0.02, w['thickness']/2):
            if ls.project(p) > 1e-6 and ls.project(p) < ls.length-1e-6:
                hit = (w, ls); break
    if hit is None:
        probs.append(('no wall', d)); continue
    w, ls = hit
    t = w['thickness']
    s = ls.project(p)
    q = ls.interpolate(s)
    u = ls.interpolate(min(s+0.01, ls.length)); v = ls.interpolate(max(s-0.01, 0))
    dx, dy = u.x-v.x, u.y-v.y
    n = math.hypot(dx, dy); dx, dy = dx/n, dy/n
    nx, ny = -dy, dx
    off = max(t/2+0.06, 0.10)
    def side(sgn):
        pp = Point(q.x+sgn*nx*off, q.y+sgn*ny*off)
        f = next((f for f in faces if f.contains(pp)), None)
        if f is not None: return id(f)
        if CU.contains(pp): return 'core'
        return None
    a, b = side(1), side(-1)
    if a is None or b is None:
        probs.append(('side missing', d, a is None, b is None)); continue
    # opening fits inside the wall?
    if s - d['width']/2 < -1e-6 or s + d['width']/2 > ls.length+1e-6:
        probs.append(('opening overruns', d, round(s,2), round(ls.length,2)))
    links.append((a, b, d['kind']))
adj = {}
for a, b, k in links:
    adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
def reach(x):
    seen = {x}; st = [x]
    while st:
        y = st.pop()
        for z in adj.get(y, []):
            if z not in seen: seen.add(z); st.append(z)
    return seen
by = {l['idx']: l for l in labels}
for u in range(DATA['units']):
    rooms = [l for l in labels if l.get('unit') == u]
    ent = [lk for lk in links if lk[2] == 'entrance' and
           (by.get(lk[0], {}).get('unit') == u or by.get(lk[1], {}).get('unit') == u)]
    if not ent:
        probs.append(('no entrance', u)); continue
    st = ent[0][0] if by.get(ent[0][0], {}).get('unit') == u else ent[0][1]
    seen = reach(st)
    miss = [l['type'] for l in rooms if l['idx'] not in seen]
    print(f'  unit {u}: {len(rooms)} spaces, entrance ok, unreachable {miss}')
pub = [l for l in labels if 'unit' not in l]
print('  public corridor spaces:', len(pub), [round(l['face'].area, 2) for l in pub])
if pub:
    seen = reach(pub[0]['idx'])
    print('  corridor reaches cores:', sum(1 for x in seen if x == 'core'))
for p in probs: print('  !!', p)
print('--- daylight ---')
for l in labels:
    if l['type'] in ('living', 'bedroom', 'kitchen', 'dining'):
        ln = l['face'].boundary.intersection(FAC.buffer(0.01)).length
        if ln < 1.0:
            print('  !! short facade contact', l.get('unit'), l['type'], round(ln, 2))
print('done')
