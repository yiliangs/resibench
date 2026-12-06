import json, numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString, box
from shapely.ops import unary_union
import layout_def as LD
from geom import OUT, CORES, D, W

F = LD.FACADE

def door_rect(d, walls):
    p = np.array(d['at'])
    best = None; bestd = 1e9
    for w in walls:
        ln = LineString(w['path'])
        dist = ln.distance(Point(p))
        if dist < bestd:
            bestd = dist; best = w
    if best is None or bestd > 0.06:
        return None, None, bestd
    c = list(best['path'])
    seg = None; sd = 1e9
    for i in range(len(c)-1):
        s = LineString([c[i], c[i+1]])
        dd = s.distance(Point(p))
        if dd < sd:
            sd = dd; seg = (np.array(c[i]), np.array(c[i+1]))
    a, b = seg
    v = b-a; v = v/np.hypot(*v)
    n = np.array([-v[1], v[0]])
    t = max(best['thickness'], 0.02) + 0.06
    hw = d['width']/2.0
    corners = [p - v*hw - n*t/2, p + v*hw - n*t/2, p + v*hw + n*t/2, p - v*hw + n*t/2]
    return Polygon(corners), best, bestd

def evaluate(verbose=True):
    walls, labels, doors = LD.build()
    facade = OUT.difference(OUT.buffer(-F, join_style=2))
    solids = [LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
              for w in walls if w['thickness'] > 0]
    blockers = unary_union([facade] + solids + CORES)
    base = OUT.difference(blockers)
    comps = [g for g in (base.geoms if hasattr(base,'geoms') else [base]) if g.area > 1e-6]
    # map each region to its component
    reg_of = {}
    rows = []
    for r in LD.REG:
        cand = sorted(((s.intersection(r['poly']).area, i) for i,s in enumerate(comps)), key=lambda x:-x[0])
        a, i = cand[0]
        reg_of[i] = r
        rows.append((r, comps[i], a, i))
    problems = []
    # one label per component?
    for i,s in enumerate(comps):
        if i not in reg_of and s.area > 0.25:
            problems.append(f'unlabeled space {s.area:.2f} at {np.round(s.bounds,2)}')
    # doors
    adj = {i:set() for i in range(len(comps))}
    for d in doors:
        r, w, dist = door_rect(d, walls)
        if r is None:
            problems.append(f'door {d["at"]} not on wall (dist {dist:.3f})'); continue
        touch = [i for i,c in enumerate(comps) if c.buffer(0.004).intersects(r)]
        if len(touch) != 2:
            problems.append(f'door {d["at"]} {d["kind"]} touches {len(touch)} spaces')
        for a in touch:
            for b in touch:
                if a!=b: adj[a].add(b)
        d['_touch'] = touch
    nets = {}
    for r,s,a,i in rows:
        if r['unit'] is not None and r['type'] != 'balcony':
            nets[r['unit']] = nets.get(r['unit'],0)+a
    if verbose:
        print('--- rooms ---')
        for r,s,a,i in sorted(rows, key=lambda x:(str(x[0]['unit']),x[0]['name'])):
            print(f"{r['name']:10s} u{str(r['unit']):4s} {r['type']:10s} {a:7.2f}  {np.round(s.bounds,2)}")
        print('--- nets ---')
        for p in D['programme']:
            u=p['unit_index']; got=nets.get(u,0)
            print(f"unit {u}: {got:7.2f} / {p['net_area']}  ({100*(got-p['net_area'])/p['net_area']:+.1f}%)")
        print('total net', round(sum(nets.values()),2), 'target', sum(p['net_area'] for p in D['programme']))
        print('public corridor', round(sum(a for r,s,a,i in rows if r['unit'] is None),2))
        # connectivity
        for u in range(D['units']):
            ids = [i for r,s,a,i in rows if r['unit']==u]
            seen=set(); stack=[ids[0]]
            while stack:
                x=stack.pop()
                if x in seen: continue
                seen.add(x)
                stack += [y for y in adj[x] if y in ids and y not in seen]
            miss = [reg_of[i]['name'] for i in ids if i not in seen]
            if miss: problems.append(f'unit {u} disconnected: {miss}')
            ent = [d for d in doors if d['kind']=='entrance' and any(reg_of.get(i) and reg_of[i]['unit']==u for i in d.get('_touch',[]))]
            if len(ent)!=1: problems.append(f'unit {u} entrances={len(ent)}')
            # entrance must reach public corridor
            for d in ent:
                if not any(reg_of.get(i) and reg_of[i]['unit'] is None for i in d['_touch']):
                    problems.append(f'unit {u} entrance not on public corridor')
        # daylight
        for r,s,a,i in rows:
            if r['type'] in ('living','bedroom'):
                if s.buffer(0.05).intersection(facade).area < 0.05:
                    problems.append(f"no window: {r['name']} ({r['type']})")
        # sizes
        for r,s,a,i in rows:
            mrr = s.minimum_rotated_rectangle
            c = list(mrr.exterior.coords)
            wd = min(np.hypot(*(np.array(c[1])-np.array(c[0]))), np.hypot(*(np.array(c[2])-np.array(c[1]))))
            t = r['type']
            if t=='living' and a < 16: problems.append(f"living too small {r['name']} {a:.1f}")
            if t=='bedroom' and (a < 9.5 or wd < 2.2): problems.append(f"bedroom small/narrow {r['name']} {a:.1f} w{wd:.2f}")
            if t=='bathroom' and a < 3.0: problems.append(f"bath small {r['name']} {a:.1f}")
            if t=='kitchen' and a < 4.0: problems.append(f"kitchen small {r['name']} {a:.1f}")
            if t=='corridor' and r['unit'] is not None and wd < 0.95: problems.append(f"hall narrow {r['name']} w{wd:.2f}")
        # room counts
        for p in D['programme']:
            u=p['unit_index']
            nb = sum(1 for r,s,a,i in rows if r['unit']==u and r['type']=='bedroom')
            nl = sum(1 for r,s,a,i in rows if r['unit']==u and r['type']=='living')
            nk = sum(1 for r,s,a,i in rows if r['unit']==u and r['type']=='kitchen')
            got = nb+nl+0.5*nk
            if abs(got-p['rooms'])>1e-6: problems.append(f"unit {u} room count {got} != {p['rooms']}")
        print('--- problems ---')
        for p in problems: print('  !!', p)
        if not problems: print('  none')
    return walls, labels, doors, rows, nets, comps, reg_of, problems

if __name__ == '__main__':
    evaluate()
