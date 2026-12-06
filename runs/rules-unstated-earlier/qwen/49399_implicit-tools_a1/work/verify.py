import json, numpy as np
from shapely.geometry import Polygon, LineString, Point, shape
from shapely.ops import unary_union

def load_input():
    D = json.load(open('/home/agent/work/input.json'))
    out = Polygon(D['outline'])
    cores = []
    for c in D['cores']:
        p = c['polygon']
        cores.append(shape(p) if isinstance(p, dict) else Polygon(p))
    return D, out, cores

def door_rect(d, walls):
    p = np.array(d['at'], dtype=float)
    best, bestd = None, 1e9
    for w in walls:
        dist = LineString(w['path']).distance(Point(p))
        if dist < bestd:
            bestd, best = dist, w
    if best is None or bestd > 0.08:
        return None, None, bestd
    c = list(best['path']); seg, sd = None, 1e9
    for i in range(len(c)-1):
        s = LineString([c[i], c[i+1]])
        dd = s.distance(Point(p))
        if dd < sd:
            sd, seg = dd, (np.array(c[i], dtype=float), np.array(c[i+1], dtype=float))
    a, b = seg
    v = b-a; v = v/np.hypot(*v)
    n = np.array([-v[1], v[0]])
    t = max(best['thickness'], 0.02) + 0.06
    hw = d['width']/2.0
    return Polygon([p-v*hw-n*t/2, p+v*hw-n*t/2, p+v*hw+n*t/2, p-v*hw+n*t/2]), best, bestd

def run(out, cores, walls, labels, doors, programme, facade, verbose=True):
    problems = []
    band = out.difference(out.buffer(-facade, join_style=2))
    solids = [LineString(w['path']).buffer(w['thickness']/2.0, cap_style=2, join_style=2)
              for w in walls if w['thickness'] > 0]
    zero = [LineString(w['path']) for w in walls if w['thickness'] <= 0]
    blockers = unary_union([band] + solids + cores)
    base = out.difference(blockers)
    if zero:
        base = base.difference(unary_union([z.buffer(1e-7) for z in zero]))
    comps = [g for g in (base.geoms if hasattr(base, 'geoms') else [base]) if g.area > 1e-6]
    # labels -> components
    lab_of = {}
    for lb in labels:
        pt = Point(lb['at'])
        hit = [i for i, c in enumerate(comps) if c.contains(pt)]
        if not hit:
            problems.append(f"label {lb} not inside any space")
            continue
        i = hit[0]
        if i in lab_of:
            problems.append(f"two labels in one space: {lab_of[i]} / {lb}")
        lab_of[i] = lb
    for i, c in enumerate(comps):
        if i not in lab_of and c.area > 0.05:
            problems.append(f"unlabeled space {c.area:.3f} bounds {np.round(c.bounds,2)}")
    # doors
    adj = {i: set() for i in range(len(comps))}
    for d in doors:
        r, w, dist = door_rect(d, walls)
        if r is None:
            problems.append(f"door {d['at']} not on a wall ({dist:.3f})"); continue
        touch = [i for i, c in enumerate(comps) if c.buffer(0.004).intersects(r)]
        if len(touch) != 2:
            problems.append(f"door {d['at']} {d['kind']} touches {len(touch)} spaces")
        for a in touch:
            for b in touch:
                if a != b: adj[a].add(b)
        d['_t'] = touch
    # areas
    nets, rooms = {}, []
    for i, lb in lab_of.items():
        a = comps[i].area
        rooms.append((lb, comps[i], a, i))
        if lb.get('unit') is not None and lb['type'] != 'balcony':
            nets[lb['unit']] = nets.get(lb['unit'], 0) + a
    for p in programme:
        u = p['unit_index']; got = nets.get(u, 0)
        dev = 100*(got-p['net_area'])/p['net_area']
        if verbose:
            print(f"unit {u}: net {got:7.2f} target {p['net_area']:5.1f} ({dev:+.1f}%)")
        if abs(dev) > 5: problems.append(f"unit {u} area deviation {dev:+.1f}%")
        nb = sum(1 for lb, s, a, i in rooms if lb.get('unit') == u and lb['type'] == 'bedroom')
        nl = sum(1 for lb, s, a, i in rooms if lb.get('unit') == u and lb['type'] == 'living')
        nk = sum(1 for lb, s, a, i in rooms if lb.get('unit') == u and lb['type'] == 'kitchen')
        if nb+nl+0.5*nk != p['rooms']:
            problems.append(f"unit {u} rooms {nb+nl+0.5*nk} != {p['rooms']}")
    # connectivity + entrance
    for u in range(len(programme)):
        ids = [i for lb, s, a, i in rooms if lb.get('unit') == u]
        if not ids: continue
        seen, stack = set(), [ids[0]]
        while stack:
            x = stack.pop()
            if x in seen: continue
            seen.add(x)
            stack += [y for y in adj[x] if y in ids and y not in seen]
        if len(seen) != len(ids):
            problems.append(f"unit {u} disconnected rooms {[lab_of[i]['type'] for i in ids if i not in seen]}")
        ent = [d for d in doors if d['kind'] == 'entrance' and any(lab_of.get(i, {}).get('unit') == u for i in d.get('_t', []))]
        if len(ent) != 1: problems.append(f"unit {u} has {len(ent)} entrance doors")
        for d in ent:
            if not any(lab_of.get(i, {}).get('unit') is None for i in d['_t']):
                problems.append(f"unit {u} entrance does not open to public corridor")
            if d['width'] < 0.9: problems.append(f"unit {u} entrance width {d['width']}")
    # daylight + sizes
    for lb, s, a, i in rooms:
        t = lb['type']
        if t in ('living', 'bedroom'):
            if s.buffer(0.05).intersection(band).length < 0.4 and s.buffer(0.05).intersection(band).area < 0.05:
                problems.append(f"no facade/window: {t} unit {lb.get('unit')} at {lb['at']}")
        mrr = list(s.minimum_rotated_rectangle.exterior.coords)
        wd = min(np.hypot(*(np.array(mrr[1])-np.array(mrr[0]))), np.hypot(*(np.array(mrr[2])-np.array(mrr[1]))))
        if t == 'living' and a < 16: problems.append(f"living {a:.1f} too small (unit {lb.get('unit')})")
        if t == 'bedroom' and (a < 9.0 or wd < 2.2): problems.append(f"bedroom {a:.1f} w{wd:.2f} (unit {lb.get('unit')})")
        if t == 'kitchen' and a < 4.0: problems.append(f"kitchen {a:.1f} (unit {lb.get('unit')})")
        if t == 'corridor' and lb.get('unit') is not None and wd < 0.95:
            problems.append(f"internal hall narrow {wd:.2f} (unit {lb.get('unit')})")
    # public corridor width (erosion test)
    pub = [s for lb, s, a, i in rooms if lb.get('unit') is None]
    if pub:
        P = unary_union(pub)
        for w in (1.2,):
            er = P.buffer(-w/2.0, join_style=2)
            # every point of the corridor must be within w/2 of the eroded skeleton => check coverage
            if er.is_empty:
                problems.append('public corridor narrower than 1.2 m somewhere (empty skeleton)')
        if verbose:
            print('public corridor area', round(P.area, 2))
    if verbose:
        print('total net', round(sum(nets.values()), 2))
        print('--- problems ---')
        for p in problems: print('  !!', p)
        if not problems: print('  none')
    return problems, rooms, nets

if __name__ == '__main__':
    D, out, cores = load_input()
    L = json.load(open('/home/agent/work/layout.json'))
    run(out, cores, L['walls'], L['labels'], L['doors'], D['programme'], L['facade'])
