import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import design as G

wg, wl, eg, el, R = G.wg, G.wl, G.eg, G.el, G.R

def wpt(u, v): return wg(np.array([u, v], dtype=float))
def ept(s, t): return eg(np.array([s, t], dtype=float))
def stair_w_at_v(v):
    p0 = eg([G.SW_S, 0.0]); d = eg([G.SW_S, 1.0]) - p0
    dv = wl(p0 + d)[1] - wl(p0)[1]
    t = (v - wl(p0)[1]) / dv
    return p0 + t*d

# door: (name, global point, width, kind, frame, dir_local, roomA, roomB)
DOORS = [
 ('stair-land0', stair_w_at_v(7.50), 1.00, 'room', 'E', (0,1), 'CORE3', 'land0'),
 ('land0-hall0', wpt(12.05, 6.25), 0.95, 'entrance', 'W', (1,0), 'land0', 'hall0'),
 ('hall0-bath0', wpt(9.80, 6.25), 0.80, 'room', 'W', (1,0), 'hall0', 'bath0'),
 ('hall0-kitchen0', wpt(9.85, 3.55), 0.85, 'room', 'W', (1,0), 'hall0', 'kitchen0'),
 ('hall0-living0', wpt(8.60, 4.25), 0.90, 'room', 'W', (0,1), 'hall0', 'living0'),
 ('hall0-bed0', wpt(8.60, 5.60), 0.85, 'room', 'W', (0,1), 'hall0', 'bed0'),
 ('kitchen0-store0', wpt(11.10, 1.60), 0.80, 'room', 'W', (0,1), 'kitchen0', 'store0'),
 ('living0-loggia0', wpt(3.25, 2.00), 1.20, 'room', 'W', (0,1), 'living0', 'loggia0'),
 ('stair-land1', ept(2.97, 4.73), 1.00, 'room', 'E', (0,1), 'CORE3', 'land1'),
 ('land1-corr1', ept(4.75, 4.85), 0.95, 'entrance', 'E', (0,1), 'land1', 'corr1'),
 ('corr1-bed1a', ept(6.70, 4.20), 0.85, 'room', 'E', (1,0), 'corr1', 'bed1a'),
 ('corr1-kitchen1', ept(10.70, 4.20), 0.85, 'room', 'E', (1,0), 'corr1', 'kitchen1'),
 ('corr1-bath1a', ept(6.40, 7.115), 0.80, 'room', 'E', (1,0), 'corr1', 'bath1a'),
 ('corr1-bath1b', ept(4.75, 6.50), 0.80, 'room', 'E', (0,1), 'corr1', 'bath1b'),
 ('corr1-bed1b', ept(10.50, 5.51), 0.85, 'room', 'E', (1,0), 'corr1', 'bed1b'),
 ('corr1-living1', ept(12.70, 4.85), 0.95, 'room', 'E', (0,1), 'corr1', 'living1'),
 ('kitchen1-living1', ept(12.70, 2.20), 1.20, 'room', 'E', (0,1), 'kitchen1', 'living1'),
 ('bed1a-store1', ept(4.75, 1.90), 0.80, 'room', 'E', (0,1), 'bed1a', 'store1'),
 ('living1-bed1c', ept(15.00, 5.51), 0.85, 'room', 'E', (1,0), 'living1', 'bed1c'),
 ('living1-bed1d', ept(19.20, 5.51), 0.85, 'room', 'E', (1,0), 'living1', 'bed1d'),
 ('living1-loggia1', ept(21.20, 2.90), 1.20, 'room', 'E', (0,1), 'living1', 'loggia1'),
]

def main():
    rs, wb, inner = G.rooms(G.WALLS)
    # map expected rooms
    pol = {}
    for name, typ, unit, fr, probe in G.EXPECT:
        p = Point((wg if fr=='W' else eg)(np.array(probe, dtype=float)))
        hit = [r for r in rs if r.contains(p)]
        assert len(hit) == 1, (name, len(hit))
        pol[name] = hit[0]
    pol['CORE3'] = G.CORES[3]
    # wall lookup
    segs = []
    for fr, pts, t in G.WALLS:
        f = wg if fr=='W' else eg
        g = [f(np.array(p, dtype=float)) for p in pts]
        for i in range(len(g)-1):
            segs.append((g[i], g[i+1], t))
    ok = True
    for name, p, w, kind, fr, dloc, a, b in DOORS:
        f = wg if fr=='W' else eg
        d = f(np.array(dloc, dtype=float)) - f(np.array([0.0,0.0]))
        d = d/np.linalg.norm(d); n = np.array([-d[1], d[0]])
        cand = [(s,e,t) for s,e,t in segs
                if abs(np.cross(e-s, p-s)/np.linalg.norm(e-s)) < 0.02
                and -0.01 <= np.dot(p-s, (e-s)/np.linalg.norm(e-s)) <= np.linalg.norm(e-s)+0.01]
        if not cand:
            print('DOOR', name, 'NOT ON A WALL'); ok = False; continue
        th = max(c[2] for c in cand)
        bad = []
        for off in (-w/2+0.04, 0.0, w/2-0.04):
            for sgn in (+1, -1):
                q = Point(p + d*off + n*sgn*(th/2+0.06))
                exp = a if sgn > 0 else b
                # determine which side is which
                hits = [k for k, v in pol.items() if v.contains(q)]
                if not hits: bad.append((off, sgn, 'none'))
                elif hits[0] not in (a, b): bad.append((off, sgn, hits[0]))
        # side consistency
        qa = Point(p + n*(th/2+0.06)); qb = Point(p - n*(th/2+0.06))
        ha = [k for k,v in pol.items() if v.contains(qa)]
        hb = [k for k,v in pol.items() if v.contains(qb)]
        if set(ha+hb) != {a,b}:
            print('DOOR %-18s sides %s / %s expected %s %s' % (name, ha, hb, a, b)); ok = False
        if bad:
            print('DOOR %-18s opening leaks %s' % (name, bad)); ok = False
    print('doors ok' if ok else 'DOOR PROBLEMS')
    # connectivity
    import collections
    adj = collections.defaultdict(set)
    for name, p, w, kind, fr, dloc, a, b in DOORS:
        adj[a].add(b); adj[b].add(a)
    for unit, entry in ((0,'land0'), (1,'land1')):
        seen = set(); stack = ['CORE3']
        while stack:
            x = stack.pop()
            if x in seen: continue
            seen.add(x); stack += list(adj[x]-seen)
        names = [n for n,t,u,fr,pr in G.EXPECT if u == unit]
        missing = [n for n in names if n not in seen]
        print('unit', unit, 'unreachable:', missing)
    # build json
    walls = [{'path': [R((wg if fr=='W' else eg)(np.array(p, dtype=float))) for p in pts], 'thickness': t}
             for fr, pts, t in G.WALLS]
    labels = []
    for name, typ, unit, fr, probe in G.EXPECT:
        c = pol[name].representative_point()
        lab = {'at': R(c.coords[0]), 'type': typ}
        if unit is not None: lab['unit'] = unit
        labels.append(lab)
    doors = [{'at': R(p), 'width': w, 'kind': k} for name,p,w,k,fr,dl,a,b in DOORS]
    obj = {'facade': G.FAC, 'walls': walls, 'labels': labels, 'doors': doors}
    json.dump(obj, open('/home/agent/work/layout.json','w'), indent=1)
    print('wrote layout.json  walls %d labels %d doors %d' % (len(walls), len(labels), len(doors)))
    return obj, pol, rs

if __name__ == '__main__':
    main()
