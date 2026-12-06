import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString, GeometryCollection
from shapely.ops import unary_union, split, polygonize
from geo import OUTLINE, CORES, PLATE, T, UV

def wall_band(w):
    t = w['thickness']
    ls = LineString(w['path'])
    if t <= 0:
        return None
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def build_spaces(facade, walls, labels, doors):
    inner = OUTLINE.buffer(-facade)
    bands = [wall_band(w) for w in walls if w['thickness'] > 0]
    wb = unary_union([b for b in bands if b]) if bands else Polygon()
    cores = unary_union([p for _, p in CORES])
    free = inner.difference(wb).difference(cores)
    zeros = [LineString(w['path']) for w in walls if w['thickness'] <= 0]
    if zeros:
        merged = unary_union([free.boundary] + zeros)
        polys = list(polygonize(merged))
    else:
        polys = []
        def collect(g):
            if g.is_empty: return
            if g.geom_type == 'Polygon': polys.append(g)
            elif g.geom_type in ('MultiPolygon','GeometryCollection'):
                for gg in g.geoms: collect(gg)
        collect(free)
    polys = [p for p in polys if p.area > 0.02 and free.contains(p.representative_point())]
    # assign labels
    cells = []
    for p in polys:
        lab = None
        for L in labels:
            if p.contains(Point(L['at'])):
                lab = L; break
        cells.append({'poly': p, 'label': lab, 'area': p.area})
    return cells, wb, cores, inner

def owner(c):
    L = c['label']
    if L is None: return 'unused'
    if L['type'] == 'corridor' and 'unit' not in L: return 'public'
    return ('unit', L.get('unit'))

def check(facade, walls, labels, doors, verbose=True):
    cells, wb, cores, inner = build_spaces(facade, walls, labels, doors)
    net = {}
    balcony = {}
    unused = 0.0
    public_area = 0.0
    unlabeled = []
    for c in cells:
        o = owner(c)
        if o == 'unused':
            unused += c['area']; unlabeled.append(c)
        elif o == 'public':
            public_area += c['area']
        else:
            u = o[1]
            if c['label']['type'] == 'balcony':
                balcony[u] = balcony.get(u,0)+c['area']
            else:
                net[u] = net.get(u,0)+c['area']
    coverage = (OUTLINE.area - unused)/OUTLINE.area
    # demising adjacency
    problems = []
    n = len(cells)
    for i in range(n):
        for j in range(i+1, n):
            a, b = cells[i], cells[j]
            oa, ob = owner(a), owner(b)
            if oa == 'unused' or ob == 'unused': continue
            if oa == ob: continue
            # both public? skip
            shared = a['poly'].intersection(b['poly'])
            if shared.length > 0.05:
                problems.append(('DEMISE', oa, ob, round(shared.length,2)))
    # unit vs core
    for c in cells:
        o = owner(c)
        if isinstance(o, tuple):
            for t, p in CORES:
                sh = c['poly'].intersection(p.boundary)
                if sh.length > 0.05:
                    problems.append(('CORE-TOUCH', o, t, round(sh.length,2)))
    # doors
    door_info = []
    for d in doors:
        pt = Point(d['at'])
        onwall = wb.contains(pt) or wb.boundary.distance(pt) < 0.02
        # find wall direction
        best = None; bd = 1e9
        for w in walls:
            ls = LineString(w['path'])
            dd = ls.distance(pt)
            if dd < bd: bd = dd; best = w
        sideA = sideB = None
        if best is not None:
            ls = LineString(best['path'])
            # nearest segment direction
            coords = list(ls.coords)
            seg = None; sd = 1e9
            for k in range(len(coords)-1):
                s = LineString([coords[k], coords[k+1]])
                dd = s.distance(pt)
                if dd < sd: sd = dd; seg = (coords[k], coords[k+1])
            if seg:
                dx = seg[1][0]-seg[0][0]; dy = seg[1][1]-seg[0][1]
                ln = math.hypot(dx,dy) or 1
                nx, ny = -dy/ln, dx/ln
                off = best['thickness']/2 + 0.06
                pa = Point(d['at'][0]+nx*off, d['at'][1]+ny*off)
                pb = Point(d['at'][0]-nx*off, d['at'][1]-ny*off)
                for c in cells:
                    if c['poly'].contains(pa): sideA = owner(c)
                    if c['poly'].contains(pb): sideB = owner(c)
                # core side?
                for t,p in CORES:
                    if p.contains(pa): sideA = ('core',t)
                    if p.contains(pb): sideB = ('core',t)
        door_info.append((d, onwall, bd, sideA, sideB))
        if not onwall:
            problems.append(('DOOR-OFF-WALL', d['at'], round(bd,3)))
        if d['kind'] == 'entrance':
            ok = (isinstance(sideA,tuple) and sideA[0]=='unit' and (sideB=='public' or (isinstance(sideB,tuple) and sideB[0]=='core'))) or \
                 (isinstance(sideB,tuple) and sideB[0]=='unit' and (sideA=='public' or (isinstance(sideA,tuple) and sideA[0]=='core')))
            if not ok: problems.append(('ENTRANCE-BAD', d['at'], sideA, sideB))
        else:
            def nonunit(s): return s == 'public' or (isinstance(s,tuple) and s[0]=='core')
            ok = (sideA == sideB and isinstance(sideA,tuple)) or (nonunit(sideA) and nonunit(sideB))
            if not ok:
                problems.append(('ROOM-DOOR-BAD', d['at'], sideA, sideB))
    if verbose:
        print('COVERAGE %.3f (unused %.2f m2)' % (coverage, unused))
        print('PUBLIC corridor area %.2f' % public_area)
        print('NET AREAS:')
        prog = {p['unit_index']: p for p in __import__('geo').INPUT['programme']}
        for u in sorted(prog):
            print('  unit %d target %d  net %.1f  balcony %.1f  diff %+.1f' % (
                u, prog[u]['net_area'], net.get(u,0), balcony.get(u,0), net.get(u,0)-prog[u]['net_area']))
        print('PROBLEMS (%d):' % len(problems))
        for p in problems[:60]: print('  ', p)
        if unlabeled:
            print('UNLABELED cells:')
            for c in unlabeled[:20]:
                cen = c['poly'].representative_point()
                print('   area %.2f at (%.2f,%.2f) uv(%.1f,%.1f)' % (c['area'], cen.x, cen.y, *UV(cen.x,cen.y)))
    return dict(coverage=coverage, net=net, problems=problems, cells=cells, unused=unused)

if __name__ == '__main__':
    import sys
    d = json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
    check(d['facade'], d['walls'], d['labels'], d['doors'])
