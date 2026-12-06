import json, sys, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import strtree
from data import OUT, CORES, DATA

prog = {p['unit_index']: p for p in DATA['programme']}


def load(path='/home/agent/work/layout.json'):
    return json.load(open(path))


def analyse(obj, verbose=True):
    fac = obj['facade']
    interior = OUT.buffer(-fac)
    bands, zeros = [], []
    for w in obj['walls']:
        ls = LineString(w['path'])
        t = w['thickness']
        if t > 0:
            bands.append(ls.buffer(t / 2.0, cap_style=2, join_style=2))
        else:
            zeros.append(ls)
    free = interior.difference(unary_union(bands)).difference(unary_union(CORES))
    if zeros:
        free = free.difference(unary_union(zeros).buffer(1e-7))
    faces = [p for p in polygonize(unary_union([free.boundary] + zeros)) if p.representative_point().within(free) or free.contains(p.representative_point())]
    faces = [p for p in faces if p.area > 0.05]
    tree = strtree.STRtree(faces)

    def face_at(pt):
        idx = tree.query(Point(pt))
        for i in idx:
            if faces[i].covers(Point(pt)):
                return int(i)
        return None

    res = {'faces': faces, 'face_at': face_at, 'interior': interior, 'free': free}
    labels = []
    for l in obj['labels']:
        i = face_at(l['at'])
        labels.append((l, i))
    assigned = {}
    for l, i in labels:
        if i is None:
            if verbose:
                print('!! label labels nothing:', l)
            continue
        if i in assigned and assigned[i] != (l['type'], l.get('unit')):
            if verbose:
                print('!! two labels in one face:', assigned[i], (l['type'], l.get('unit')), 'area', round(faces[i].area, 2))
        assigned[i] = (l['type'], l.get('unit'))
    units = {}
    public = []
    for i, (ty, un) in assigned.items():
        ar = faces[i].area
        if un is None:
            public.append((i, ty, ar))
        else:
            units.setdefault(un, []).append((i, ty, ar))
    unused = free.area - sum(faces[i].area for i in assigned)
    if verbose:
        print('free area %.2f  labelled %.2f  unused %.2f' % (free.area, sum(faces[i].area for i in assigned), unused))
        for un in sorted(units):
            rooms = units[un]
            tot = sum(r[2] for r in rooms)
            nb = sum(1 for r in rooms if r[1] == 'bedroom')
            nl = sum(1 for r in rooms if r[1] == 'living')
            nk = sum(1 for r in rooms if r[1] == 'kitchen')
            cnt = nb + nl + 0.5 * nk
            tgt = prog[un]
            print('unit %d: net %6.2f (target %3d, %+5.1f%%)  rooms %.1f (target %.1f)  %s' %
                  (un, tot, tgt['net_area'], 100 * (tot - tgt['net_area']) / tgt['net_area'], cnt, tgt['rooms'],
                   ' '.join('%s=%.1f' % (r[1], r[2]) for r in sorted(rooms, key=lambda x: x[1]))))
        for i, ty, ar in public:
            print('public %s %.2f' % (ty, ar))
    # windows
    if verbose:
        ib = interior.boundary
        for i, (ty, un) in sorted(assigned.items(), key=lambda kv: (kv[1][1] is None, kv[1][1], kv[1][0])):
            if ty in ('living', 'bedroom', 'kitchen'):
                ln = faces[i].boundary.intersection(ib.buffer(0.02)).length
                if ln < 0.6:
                    print('!! no window: unit %s %s area %.1f (facade contact %.2f)' % (un, ty, faces[i].area, ln))
    # doors -> graph
    adj = {i: set() for i in range(len(faces))}
    dobj = []
    for d in obj['doors']:
        pt = Point(d['at'])
        # find wall containing it
        best = None
        for w in obj['walls']:
            ls = LineString(w['path'])
            if ls.distance(pt) < 0.06:
                best = w
                break
        if best is None:
            if verbose:
                print('!! door not on a wall:', d)
            dobj.append((d, None, None))
            continue
        ls = LineString(best['path'])
        s = ls.project(pt)
        p0 = ls.interpolate(max(0, s - 0.05))
        p1 = ls.interpolate(min(ls.length, s + 0.05))
        dx, dy = p1.x - p0.x, p1.y - p0.y
        n = math.hypot(dx, dy)
        nx, ny = -dy / n, dx / n
        off = best['thickness'] / 2.0 + 0.06
        a = face_at((pt.x + nx * off, pt.y + ny * off))
        bb = face_at((pt.x - nx * off, pt.y - ny * off))
        dobj.append((d, a, bb))
        if a is None or bb is None:
            if verbose:
                print('!! door does not connect two spaces:', d, a, bb)
        else:
            adj[a].add(bb)
            adj[bb].add(a)
        # door must fit inside the wall segment
        if s - d['width'] / 2 < -0.02 or s + d['width'] / 2 > ls.length + 0.02:
            if verbose:
                print('!! door overruns wall end:', d, 'pos %.2f len %.2f' % (s, ls.length))
    # open-plan (zero thickness) separations count as connections
    for w in obj['walls']:
        if w['thickness'] > 0:
            continue
        ls = LineString(w['path'])
        n = max(2, int(ls.length / 0.25))
        for k in range(n):
            s = ls.length * (k + 0.5) / n
            p = ls.interpolate(s)
            p0 = ls.interpolate(max(0, s - 0.05))
            p1 = ls.interpolate(min(ls.length, s + 0.05))
            dx, dy = p1.x - p0.x, p1.y - p0.y
            nn = math.hypot(dx, dy)
            nx, ny = -dy / nn, dx / nn
            a = face_at((p.x + nx * 0.05, p.y + ny * 0.05))
            bb = face_at((p.x - nx * 0.05, p.y - ny * 0.05))
            if a is not None and bb is not None:
                adj[a].add(bb)
                adj[bb].add(a)
    res.update(adj=adj, assigned=assigned, units=units, dobj=dobj, labels=labels, unused=unused)
    # connectivity: every room reachable from its entrance
    if verbose:
        for un in sorted(units):
            ids = [r[0] for r in units[un]]
            ent = [ (a,b) for d,a,b in dobj if d['kind']=='entrance' and (a in ids or b in ids)]
            if not ent:
                print('!! unit %d has no entrance door' % un)
            seen = set(ids)
            # start from rooms touched by entrance
            start = set()
            for a,bb in ent:
                if a in ids: start.add(a)
                if bb in ids: start.add(bb)
            stack = list(start)
            reach = set(start)
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if y in ids and y not in reach:
                        reach.add(y); stack.append(y)
            miss = [assigned[i] for i in ids if i not in reach]
            if miss:
                print('!! unit %d unreachable rooms: %s' % (un, miss))
            # entrance must lead to public corridor
            okpub = False
            for d,a,bb in dobj:
                if d['kind']!='entrance': continue
                for x,y in ((a,bb),(bb,a)):
                    if x in ids and y in assigned and assigned[y][1] is None:
                        okpub = True
            if not okpub:
                print('!! unit %d entrance not to public space' % un)
        # public corridor connected to staircase?
        pubids = [i for i,(ty,un) in assigned.items() if un is None]
        for i in pubids:
            touch = min(faces[i].distance(c) for c in CORES)
            print('public face %d area %.1f  min dist to core %.3f' % (i, faces[i].area, touch))
    return res


if __name__ == '__main__':
    obj = load(sys.argv[1] if len(sys.argv) > 1 else '/home/agent/work/layout.json')
    analyse(obj)
