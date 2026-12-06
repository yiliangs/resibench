import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(data['outline'])
F = lay['facade']
cores = [Polygon(c['polygon']) for c in data['cores']]

interior = OUT.buffer(-F, join_style=2, mitre_limit=20)
band = OUT.difference(interior)

wall_solids, zero_lines, wall_info = [], [], []
for w in lay['walls']:
    ls = LineString(w['path'])
    t = w['thickness']
    if t > 0:
        wall_solids.append(ls.buffer(t/2, cap_style=3, join_style=2, mitre_limit=20))
    else:
        zero_lines.append(ls)
    wall_info.append((ls, t))

solid = unary_union(wall_solids + cores)
frags = []
base = interior.difference(solid)
for g in (base.geoms if hasattr(base, 'geoms') else [base]):
    if g.area < 1e-6: continue
    parts = [g]
    for zl in zero_lines:
        np = []
        for p in parts:
            if p.intersects(zl):
                try:
                    r = split(p, zl)
                    np.extend([q for q in r.geoms if q.area > 1e-6])
                except Exception:
                    np.append(p)
            else:
                np.append(p)
        parts = np
    frags.extend(parts)

# assign labels
prog = {p['unit_index']: p for p in data['programme']}
assigned = {}
for lab in lay['labels']:
    pt = Point(lab['at'])
    hits = [i for i, f in enumerate(frags) if f.covers(pt) and not f.boundary.distance(pt) < 1e-9]
    hits = [i for i, f in enumerate(frags) if f.contains(pt)]
    if len(hits) != 1:
        print('LABEL PROBLEM', lab, 'hits', len(hits))
        continue
    i = hits[0]
    if i in assigned: print('DUPLICATE LABEL in frag', i, lab, assigned[i])
    assigned[i] = lab

print('--- fragments ---')
unit_area = {}
unlab = 0.0
for i, f in enumerate(frags):
    lab = assigned.get(i)
    c = f.representative_point()
    if lab:
        u = lab.get('unit')
        if u is not None:
            unit_area[u] = unit_area.get(u, 0) + f.area
        print('frag %2d area %7.2f  %-10s unit=%s  at (%.2f,%.2f)' % (i, f.area, lab['type'], u, c.x, c.y))
    else:
        unlab += f.area
        if f.area > 0.05:
            print('frag %2d area %7.2f  UNLABELED at (%.2f,%.2f)' % (i, f.area, c.x, c.y))

print('--- unit areas ---')
ok = True
for u, p in prog.items():
    a = unit_area.get(u, 0)
    d = (a - p['net_area']) / p['net_area'] * 100
    flag = '' if abs(d) <= 5 else '  <<<'
    if abs(d) > 5: ok = False
    print('unit %d: %7.2f  target %d  (%+.1f%%)%s' % (u, a, p['net_area'], d, flag))

covered = unary_union([band, solid] + [frags[i] for i in assigned])
cov = covered.intersection(OUT).area / OUT.area
print('coverage %.3f  unlabeled %.2f m2' % (cov, unlab))

# ---- doors ----
def side_frag(pt):
    for i, f in enumerate(frags):
        if f.contains(pt): return ('frag', i)
    for j, c in enumerate(cores):
        if c.contains(pt): return ('core', j)
    if band.contains(pt): return ('band',)
    if not OUT.contains(pt): return ('outside',)
    return ('wall',)

print('--- doors ---')
adj = {}
for d in lay['doors']:
    pt = Point(d['at'])
    best = None
    for ls, t in wall_info:
        dd = ls.distance(pt)
        if dd < 0.03 and (best is None or dd < best[0]):
            best = (dd, ls, t)
    if best is None:
        print('DOOR NOT ON WALL', d); ok = False; continue
    dd, ls, t = best
    # direction at nearest point
    pr = ls.interpolate(ls.project(pt))
    eps = 0.01
    p1 = ls.interpolate(max(0, ls.project(pt)-eps))
    p2 = ls.interpolate(min(ls.length, ls.project(pt)+eps))
    dx, dy = p2.x-p1.x, p2.y-p1.y
    n = math.hypot(dx, dy)
    nx, ny = -dy/n, dx/n
    off = t/2 + 0.12
    a = side_frag(Point(pr.x+nx*off, pr.y+ny*off))
    b = side_frag(Point(pr.x-nx*off, pr.y-ny*off))
    def desc(s):
        if s[0]=='frag':
            lab = assigned.get(s[1])
            return '%s/%s' % (lab['type'], lab.get('unit')) if lab else 'UNLAB'
        return s[0]+str(s[1:])
    print('door %-8s w=%.2f at (%.2f,%.2f): %s <-> %s' % (d['kind'], d['width'], d['at'][0], d['at'][1], desc(a), desc(b)))
    if a[0]=='frag' and b[0]=='frag':
        adj.setdefault(a[1], set()).add(b[1])
        adj.setdefault(b[1], set()).add(a[1])
    elif a[0]=='frag' and b[0]=='core':
        adj.setdefault(a[1], set()).add(('core', b[1]))
        adj.setdefault(('core', b[1]), set()).add(a[1])
    elif b[0]=='frag' and a[0]=='core':
        adj.setdefault(b[1], set()).add(('core', a[1]))
        adj.setdefault(('core', a[1]), set()).add(b[1])
    # kind sanity
    la = assigned.get(a[1]) if a[0]=='frag' else None
    lb = assigned.get(b[1]) if b[0]=='frag' else None
    if d['kind']=='entrance':
        ua = la.get('unit') if la else None
        ub = lb.get('unit') if lb else None
        good = (ua is not None and (lb is None or lb.get('unit') is None)) or (ub is not None and (la is None or la.get('unit') is None))
        if not good: print('  BAD ENTRANCE', d); ok = False

# open-plan adjacency across zero-thickness lines
for zl in zero_lines:
    n = max(2, int(zl.length / 0.5))
    dx, dy = zl.coords[-1][0]-zl.coords[0][0], zl.coords[-1][1]-zl.coords[0][1]
    nrm = math.hypot(dx, dy)
    nx, ny = -dy/nrm, dx/nrm
    for k in range(n+1):
        p = zl.interpolate(k/n, normalized=True)
        a = side_frag(Point(p.x+nx*0.05, p.y+ny*0.05))
        b = side_frag(Point(p.x-nx*0.05, p.y-ny*0.05))
        if a[0]=='frag' and b[0]=='frag' and a[1]!=b[1]:
            la, lb = assigned.get(a[1]), assigned.get(b[1])
            if la and lb and la.get('unit')==lb.get('unit'):
                adj.setdefault(a[1], set()).add(b[1])
                adj.setdefault(b[1], set()).add(a[1])

# connectivity per unit
print('--- connectivity ---')
for u in prog:
    ids = [i for i, lab in assigned.items() if lab.get('unit')==u]
    if not ids: continue
    seen = {ids[0]}
    stack = [ids[0]]
    while stack:
        x = stack.pop()
        for y in adj.get(x, ()):
            if isinstance(y, int) and y not in seen and assigned.get(y, {}).get('unit')==u:
                seen.add(y); stack.append(y)
    miss = [i for i in ids if i not in seen]
    if miss:
        ok = False
        print('unit %d DISCONNECTED frags:' % u, [(i, assigned[i]['type']) for i in miss])
    else:
        print('unit %d ok (%d rooms)' % (u, len(ids)))
# public corridor to stairs
pub = [i for i, lab in assigned.items() if lab['type']=='corridor' and lab.get('unit') is None]
for p in pub:
    reach = set()
    stack=[p]
    seen={p}
    while stack:
        x=stack.pop()
        for y in adj.get(x,()):
            if y not in seen:
                seen.add(y); stack.append(y)
    stairs = [y for y in seen if isinstance(y, tuple) and y[0]=='core']
    print('public corridor frag %d reaches cores %s' % (p, stairs))
print('OK' if ok else 'PROBLEMS FOUND')
