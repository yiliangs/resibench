import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])

def core_poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p['holes'])
    return Polygon(p)
CORES = [core_poly(c['polygon']) for c in D['cores']]
STAIRS = [core_poly(c['polygon']) for c in D['cores'] if c['type'] == 'staircase']

def analyse(fn='/home/agent/work/layout.json', verbose=True):
    J = json.load(open(fn))
    fac = J['facade']
    band = OUT.difference(OUT.buffer(-fac))
    wr = []
    zero = []
    for w in J['walls']:
        ls = LineString(w['path'])
        t = w['thickness']
        if t > 0:
            wr.append(ls.buffer(t/2, cap_style=2, join_style=2))
        else:
            zero.append(ls)
    WU = unary_union(wr)
    CU = unary_union(CORES)
    free = OUT.difference(band).difference(WU).difference(CU)
    parts = list(free.geoms) if hasattr(free, 'geoms') else [free]
    for ls in zero:
        nxt = []
        for p in parts:
            if p.intersects(ls):
                try:
                    r = split(p, ls)
                    nxt.extend(list(r.geoms))
                except Exception:
                    nxt.append(p)
            else:
                nxt.append(p)
        parts = nxt
    parts = [p for p in parts if isinstance(p, Polygon) and p.area > 0.02]
    # assign labels
    spaces = []
    used = set()
    for lb in J['labels']:
        pt = Point(lb['at'])
        hit = [i for i, p in enumerate(parts) if p.covers(pt)]
        if len(hit) != 1:
            if verbose: print('LABEL PROBLEM', lb, 'hits', len(hit), [round(parts[i].area,2) for i in hit])
            if not hit: continue
        i = hit[0]
        if i in used and verbose:
            print('DUPLICATE LABEL in same space', lb)
        used.add(i)
        spaces.append(dict(poly=parts[i], type=lb['type'], unit=lb.get('unit'), area=parts[i].area, at=lb['at']))
    unl = [p for i, p in enumerate(parts) if i not in used]
    if verbose:
        print('spaces', len(spaces), 'unlabelled', len(unl), 'unlabelled area', round(sum(p.area for p in unl), 2))
        for p in sorted(unl, key=lambda q: -q.area)[:8]:
            print('   unused', round(p.area,3), p.centroid.x, p.centroid.y)
    # doors adjacency
    adj = {i: set() for i in range(len(spaces))}
    doorinfo = []
    for d in J['doors']:
        pt = Point(d['at'])
        # find wall direction: nearest wall segment
        best = None
        for w in J['walls']:
            ls = LineString(w['path'])
            dd = ls.distance(pt)
            if dd < 0.12 and (best is None or dd < best[0]):
                # direction at projection
                pr = ls.project(pt)
                p1 = ls.interpolate(max(0, pr-0.05)); p2 = ls.interpolate(min(ls.length, pr+0.05))
                ang = math.atan2(p2.y-p1.y, p2.x-p1.x)
                best = (dd, ang, w['thickness'])
        if best is None:
            if verbose: print('DOOR NOT ON WALL', d)
            doorinfo.append(None); continue
        ang = best[1]; t = max(best[2], 0.1)
        wdt = d['width']
        rect = box(-wdt/2, -(t/2+0.06), wdt/2, t/2+0.06)
        rect = affinity.rotate(rect, math.degrees(ang), origin=(0,0))
        rect = affinity.translate(rect, d['at'][0], d['at'][1])
        touch = [i for i, s in enumerate(spaces) if s['poly'].intersection(rect).area > 0.02]
        doorinfo.append((d, touch))
        for a in touch:
            for b in touch:
                if a != b: adj[a].add(b)
        if len(touch) != 2 and verbose:
            print('DOOR touches', len(touch), d, [ (spaces[i]['type'], spaces[i]['unit']) for i in touch])
    # open connections across zero-thickness walls
    for ls in zero:
        touch = [i for i, s in enumerate(spaces) if s['poly'].distance(ls) < 0.02 and s['poly'].boundary.intersection(ls.buffer(0.03)).length > 0.3]
        for a in touch:
            for b in touch:
                if a != b: adj[a].add(b)
    return J, spaces, adj, doorinfo, unl

def report(fn='/home/agent/work/layout.json'):
    J, spaces, adj, doorinfo, unl = analyse(fn)
    prog = {p['unit_index']: p for p in D['programme']}
    print('\n--- per unit ---')
    ok = True
    for u in sorted(prog):
        rs = [s for s in spaces if s['unit'] == u]
        net = sum(s['area'] for s in rs if s['type'] != 'balcony')
        nbed = sum(1 for s in rs if s['type'] == 'bedroom')
        nliv = sum(1 for s in rs if s['type'] == 'living')
        nkit = sum(1 for s in rs if s['type'] == 'kitchen')
        nbath = sum(1 for s in rs if s['type'] == 'bathroom')
        cnt = nbed + nliv + 0.5*nkit
        tgt = prog[u]['net_area']; exp = prog[u]['rooms']
        flag = ''
        if abs(net-tgt) > 0.1*tgt: flag += ' AREA!'
        if cnt != exp: flag += ' COUNT!'
        if nbath < 1 or nkit < 1 or nliv < 1: flag += ' MISSING!'
        if flag: ok = False
        print(f"unit {u}: net {net:6.2f} (tgt {tgt}, {100*(net-tgt)/tgt:+.1f}%) rooms {cnt} (exp {exp}) bed {nbed} bath {nbath}{flag}")
        for s in sorted(rs, key=lambda s: -s['area']):
            print(f"    {s['type']:10s} {s['area']:6.2f}")
    pub = [s for s in spaces if s['unit'] is None]
    print('public corridor area', round(sum(s['area'] for s in pub), 2))
    cov = sum(s['area'] for s in spaces) + sum(c.area for c in CORES)
    print('labelled+cores', round(cov,2), 'plate', round(OUT.area,2), 'ratio(no walls)', round(cov/OUT.area,3))
    # entrance check
    print('\n--- entrances ---')
    for u in sorted(prog):
        es = [(d, t) for d, t in doorinfo if d and d['kind'] == 'entrance' and any(spaces[i]['unit'] == u for i in t)]
        print('unit', u, 'entrances', len(es), [(spaces[i]['type'], spaces[i]['unit']) for d, t in es for i in t])
    return ok

if __name__ == '__main__':
    report(sys.argv[1] if len(sys.argv) > 1 else '/home/agent/work/layout.json')
