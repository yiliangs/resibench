import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geom import DATA, OUTLINE, CORES, wall_band, faces

lay = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'layout.json'))
inner, polys = faces(lay)
labels = lay['labels']
walls = lay['walls']
bands = [wall_band(w) for w in walls]
solid = unary_union(bands + CORES)
fac = lay['facade']
issues = []

# --- map faces to labels ---
face_of = {}
info = []
for i, p in enumerate(polys):
    hits = [j for j, l in enumerate(labels) if p.contains(Point(l['at']))]
    if len(hits) != 1:
        issues.append(f'face {i} area {p.area:.2f} has {len(hits)} labels')
        continue
    j = hits[0]
    face_of[j] = i
    info.append({'i': i, 'poly': p, 'lab': labels[j], 'area': p.area})
if len(face_of) != len(labels):
    issues.append('some labels place nothing')

def face_at(pt):
    for f in info:
        if f['poly'].contains(Point(pt)):
            return f
    return None

# --- room programme ---
print('== programme ==')
for u in DATA['programme']:
    ui, rooms, tgt = u['unit_index'], u['rooms'], u['net_area']
    fs = [f for f in info if f['lab'].get('unit') == ui]
    cnt = {}
    for f in fs:
        cnt[f['lab']['type']] = cnt.get(f['lab']['type'], 0) + 1
    swiss = cnt.get('living', 0) + cnt.get('bedroom', 0) + 0.5 * cnt.get('kitchen', 0)
    net = sum(f['area'] for f in fs)
    ok = abs(swiss - rooms) < 1e-6
    print(f"unit {ui}: swiss {swiss} (target {rooms}) {'OK' if ok else 'FAIL'}  net {net:.2f}/{tgt} ({100*(net-tgt)/tgt:+.1f}%)  {cnt}")
    if not ok:
        issues.append(f'unit {ui} room count {swiss} != {rooms}')
    if cnt.get('bathroom', 0) < 1:
        issues.append(f'unit {ui} no bathroom')
    if abs(net - tgt) / tgt > 0.05:
        issues.append(f'unit {ui} net area off by {100*(net-tgt)/tgt:.1f}%')

# --- doors: host wall, opening fit, adjacency ---
print('== doors ==')
edges = []
for d in lay['doors']:
    p = Point(d['at'])
    hosts = [k for k, w in enumerate(walls) if LineString(w['path']).distance(p) < 0.02]
    if not hosts:
        issues.append(f"door {d['at']} not on a wall centreline")
        continue
    k = hosts[0]
    w = walls[k]
    ls = LineString(w['path'])
    t = max(w['thickness'], 0.02)
    s = ls.project(p)
    # local direction
    a = ls.interpolate(max(0, s - 0.05)); b = ls.interpolate(min(ls.length, s + 0.05))
    dx, dy = b.x - a.x, b.y - a.y
    n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    nx, ny = -dy, dx
    hw = d['width'] / 2
    rect = Polygon([(p.x + dx * hw + nx * t / 2, p.y + dy * hw + ny * t / 2),
                    (p.x - dx * hw + nx * t / 2, p.y - dy * hw + ny * t / 2),
                    (p.x - dx * hw - nx * t / 2, p.y - dy * hw - ny * t / 2),
                    (p.x + dx * hw - nx * t / 2, p.y + dy * hw - ny * t / 2)])
    others = unary_union([bands[j] for j in range(len(walls)) if j != k] + CORES + [OUTLINE.difference(inner)])
    spill = rect.difference(bands[k]).difference(others).area
    if spill > 0.02:
        issues.append(f"door {d['at']} w={d['width']} opening spills {spill:.3f} m2 outside its wall")
    if d['kind'] == 'entrance' and d['width'] < 0.9:
        issues.append(f"entrance door {d['at']} too narrow")
    if d['kind'] == 'room' and d['width'] < 0.8:
        issues.append(f"room door {d['at']} too narrow")
    off = t / 2 + 0.03
    f1 = face_at((p.x + nx * off, p.y + ny * off))
    f2 = face_at((p.x - nx * off, p.y - ny * off))
    c1 = next((c for c, cp in enumerate(CORES) if cp.contains(Point(p.x + nx * off, p.y + ny * off))), None)
    c2 = next((c for c, cp in enumerate(CORES) if cp.contains(Point(p.x - nx * off, p.y - ny * off))), None)
    n1 = f1['lab'] if f1 else (f'core{c1}' if c1 is not None else 'VOID')
    n2 = f2['lab'] if f2 else (f'core{c2}' if c2 is not None else 'VOID')
    def nm(x):
        return x if isinstance(x, str) else f"{x['type']}@{x.get('unit','-')}"
    print(f"  {d['kind']:8} w={d['width']:.2f} {nm(n1)}  <->  {nm(n2)}")
    if f1 is None and c1 is None or f2 is None and c2 is None:
        issues.append(f"door {d['at']} opens into nothing ({nm(n1)} / {nm(n2)})")
    e1 = f1['i'] if f1 else f'core{c1}'
    e2 = f2['i'] if f2 else f'core{c2}'
    edges.append((e1, e2, d))
    if d['kind'] == 'entrance':
        u1 = f1['lab'].get('unit') if f1 else None
        u2 = f2['lab'].get('unit') if f2 else None
        pub1 = f1 and f1['lab']['type'] == 'corridor' and 'unit' not in f1['lab']
        pub2 = f2 and f2['lab']['type'] == 'corridor' and 'unit' not in f2['lab']
        if not ((u1 is not None and (pub2 or c2 is not None)) or (u2 is not None and (pub1 or c1 is not None))):
            issues.append(f"entrance door {d['at']} does not join a unit to public space")

# --- open-plan (zero thickness) adjacency ---
for k, w in enumerate(walls):
    if w['thickness'] > 0:
        continue
    ls = LineString(w['path'])
    for frac in (0.25, 0.5, 0.75):
        p = ls.interpolate(frac, normalized=True)
        a = ls.interpolate(max(0, frac - 0.02), normalized=True); b = ls.interpolate(min(1, frac + 0.02), normalized=True)
        dx, dy = b.x - a.x, b.y - a.y
        n = math.hypot(dx, dy); nx, ny = -dy / n, dx / n
        f1 = face_at((p.x + nx * 0.03, p.y + ny * 0.03)); f2 = face_at((p.x - nx * 0.03, p.y - ny * 0.03))
        if f1 and f2 and f1['i'] != f2['i']:
            u1, u2 = f1['lab'].get('unit'), f2['lab'].get('unit')
            if u1 != u2:
                issues.append(f'open wall {w["path"]} connects different units {u1}/{u2}')
            edges.append((f1['i'], f2['i'], {'kind': 'open'}))

# --- connectivity ---
print('== connectivity ==')
adj = {}
for a, b, d in edges:
    adj.setdefault(a, set()).add(b)
    adj.setdefault(b, set()).add(a)
pub = [f['i'] for f in info if f['lab']['type'] == 'corridor' and 'unit' not in f['lab']]
def reach(start):
    seen = {start}; st = [start]
    while st:
        x = st.pop()
        for y in adj.get(x, ()):
            if y not in seen:
                seen.add(y); st.append(y)
    return seen
if not pub:
    issues.append('no public corridor')
else:
    r = reach(pub[0])
    for p in pub[1:]:
        if p not in r:
            issues.append('public corridor faces not connected to each other')
    if 'core1' not in r:
        issues.append('public corridor not connected to staircase core')
    for u in DATA['programme']:
        ui = u['unit_index']
        fs = [f['i'] for f in info if f['lab'].get('unit') == ui]
        bad = [f for f in fs if f not in r]
        print(f'  unit {ui}: {len(fs)-len(bad)}/{len(fs)} spaces reachable from staircase')
        if bad:
            issues.append(f'unit {ui} unreachable spaces {bad}')

# --- daylight / facade contact ---
print('== daylight ==')
inner_b = inner.boundary
for f in info:
    ty = f['lab']['type']
    if ty in ('living', 'bedroom'):
        shared = f['poly'].boundary.intersection(inner_b.buffer(0.01))
        if shared.length < 0.8:
            issues.append(f"{ty} unit {f['lab'].get('unit')} has no facade window (contact {shared.length:.2f})")
    if ty in ('living', 'bedroom', 'kitchen', 'bathroom', 'storeroom'):
        mrr = f['poly'].minimum_rotated_rectangle
        xs = list(mrr.exterior.coords)
        dims = sorted([LineString(xs[i:i+2]).length for i in range(2)])
        if ty in ('living', 'bedroom') and dims[0] < 2.4:
            issues.append(f"{ty} unit {f['lab'].get('unit')} min width {dims[0]:.2f}")
        if f['area'] < {'living': 12, 'bedroom': 9.5, 'kitchen': 4, 'bathroom': 3.5, 'storeroom': 1.5}[ty]:
            issues.append(f"{ty} unit {f['lab'].get('unit')} area {f['area']:.2f} too small")

# --- public corridor width ---
pubpoly = unary_union([f['poly'] for f in info if f['lab']['type'] == 'corridor' and 'unit' not in f['lab']])
er = pubpoly.buffer(-0.6, join_style=2)
print('== public corridor ==')
print(f'  area {pubpoly.area:.2f}, eroded(0.6) pieces {len(er.geoms) if hasattr(er,"geoms") else (0 if er.is_empty else 1)}')
if er.is_empty:
    issues.append('public corridor narrower than 1.2 m')

# --- cores clear, no room over core ---
for f in info:
    for c in CORES:
        if f['poly'].intersection(c).area > 0.01:
            issues.append('room overlaps core')

print('== unused ==')
used = unary_union([f['poly'] for f in info])
left = inner.difference(unary_union([solid, used]))
print(f'  unused floor {left.area:.3f} m2')
if left.area > 0.5:
    issues.append(f'unused floor {left.area:.2f} m2')

print()
if issues:
    print('ISSUES:')
    for i in issues:
        print(' -', i)
else:
    print('ALL CHECKS PASSED')
