import math, json
from build import *
from shapely.geometry import Point, LineString

def build_index(sp):
    return sp

def find(sp, p):
    for i, g in enumerate(sp):
        if g.covers(Point(p)):
            return i
    return None

def wall_at(p):
    best = None
    for pts, t in W:
        ls = LineString(pts)
        d = ls.distance(Point(p))
        if d < 0.02:
            # local direction
            for a, b in zip(pts, pts[1:]):
                seg = LineString([a, b])
                if seg.distance(Point(p)) < 0.02:
                    dx, dy = b[0]-a[0], b[1]-a[1]
                    n = math.hypot(dx, dy)
                    best = (t, (dx/n, dy/n), seg, a, b)
                    break
        if best:
            break
    return best

def check():
    sp = spaces_uv()
    owner = {}
    kind = {}
    for pt, typ, un in L:
        i = find(sp, pt)
        owner[i] = un
        kind[i] = typ
    print('--- spaces %d, labelled %d' % (len(sp), len(owner)))
    small = [(i, g.area) for i, g in enumerate(sp) if i not in owner]
    print('unlabelled: %d, total area %.4f, max %.4f' %
          (len(small), sum(a for _, a in small), max([a for _, a in small] or [0])))
    for i, a in sorted(small, key=lambda x: -x[1])[:8]:
        print('   %.4f at %s' % (a, sp[i].representative_point().coords[0]))
    print('landings: %s' % ['%.2f' % sp[i].area for i in owner if owner[i] is None])

    # door graph
    import collections
    adj = collections.defaultdict(set)
    errs = []
    for pt, w, kd in D:
        wi = wall_at(pt)
        if wi is None:
            errs.append('door %s not on a wall' % (pt,)); continue
        t, (dx, dy), seg, a, b = wi
        off = t/2 + 0.06
        p1 = (pt[0] - dy*off, pt[1] + dx*off)
        p2 = (pt[0] + dy*off, pt[1] - dx*off)
        i1, i2 = find(sp, p1), find(sp, p2)
        if i1 is None or i2 is None or i1 == i2:
            errs.append('door %s bad adjacency %s %s' % (pt, i1, i2)); continue
        # opening must stay inside the segment
        for s in (-1, 1):
            e = (pt[0] + s*dx*w/2, pt[1] + s*dy*w/2)
            if seg.distance(Point(e)) > 0.02:
                errs.append('door %s width %.2f overruns segment' % (pt, w))
            q1 = (e[0] - dy*off, e[1] + dx*off); q2 = (e[0] + dy*off, e[1] - dx*off)
            if find(sp, q1) != i1 or find(sp, q2) != i2:
                errs.append('door %s opening crosses another space' % (pt,))
        u1, u2 = owner.get(i1, 'X'), owner.get(i2, 'X')
        if kd == 'entrance':
            if not ((u1 is None) != (u2 is None)):
                errs.append('entrance %s between %s and %s' % (pt, u1, u2))
        else:
            if u1 != u2:
                errs.append('room door %s crosses units %s/%s' % (pt, u1, u2))
        adj[i1].add(i2); adj[i2].add(i1)
    # open-plan (zero thickness) connections
    for pts, t in W:
        if t > 0:
            continue
        ls = LineString(pts)
        for k in range(1, 20):
            f = k/20.0
            p = ls.interpolate(f, normalized=True)
            a, b = pts[0], pts[-1]
            dx, dy = b[0]-a[0], b[1]-a[1]
            n = math.hypot(dx, dy); dx, dy = dx/n, dy/n
            i1 = find(sp, (p.x - dy*0.06, p.y + dx*0.06))
            i2 = find(sp, (p.x + dy*0.06, p.y - dx*0.06))
            if i1 is not None and i2 is not None:
                adj[i1].add(i2); adj[i2].add(i1)
    # connectivity per unit
    for un in sorted(set(owner[i] for i in owner if owner[i] is not None)):
        rooms = [i for i in owner if owner[i] == un]
        ent = [i for i in rooms if any(owner.get(j, 'x') is None for j in adj[i])]
        if not ent:
            errs.append('unit %d has no entrance' % un); continue
        seen = {ent[0]}
        stack = [ent[0]]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y in owner and owner[y] == un and y not in seen:
                    seen.add(y); stack.append(y)
        miss = [kind[i] for i in rooms if i not in seen]
        if miss:
            errs.append('unit %d unreachable: %s' % (un, miss))
    # public corridors reachable from stairs?
    pub = [i for i in owner if owner[i] is None]
    print('public landing spaces:', len(pub))
    for e in errs:
        print('  !!', e)
    if not errs:
        print('door/connectivity checks: OK')
    return sp, errs

def svg(sp, path):
    import svgwrite
    pass

def render(sp, fname):
    minx, miny, maxx, maxy = OUT_UV.bounds
    s = 14
    wdt = (maxx-minx)*s+40; hgt = (maxy-miny)*s+40
    def X(p):
        return ((p[0]-minx)*s+20, hgt-((p[1]-miny)*s+20))
    cols = {'living':'#ffe9a8','kitchen':'#ffd0a0','bedroom':'#cfe4ff','bathroom':'#c9f0e4',
            'corridor':'#e8e8e8','storeroom':'#e2d6f0','dining':'#ffe9a8','balcony':'#d8f5c8'}
    owner = {}; kind = {}
    for pt, typ, un in L:
        i = find(sp, pt); owner[i] = un; kind[i] = typ
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">' % (wdt, hgt)]
    out.append('<rect width="100%%" height="100%%" fill="white"/>')
    def poly(g, fill, stroke='none', sw=0):
        pts = ' '.join('%.1f,%.1f' % X(p) for p in g.exterior.coords)
        out.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (pts, fill, stroke, sw))
    poly(OUT_UV, '#444')
    poly(INNER, '#fff')
    for i, g in enumerate(sp):
        c = cols.get(kind.get(i), '#f6c6c6') if i in owner else '#ff9999'
        if i in owner and owner[i] is None:
            c = '#dcdcdc'
        poly(g, c, '#999', 0.4)
    for t, g in CORES_UV:
        poly(g, '#8a8a8a')
    for pt, typ, un in L:
        x, y = X(pt)
        out.append('<text x="%.1f" y="%.1f" font-size="7" text-anchor="middle" font-family="sans-serif">%s%s</text>'
                   % (x, y, typ[:4], '' if un is None else str(un)))
    for pt, w, kd in D:
        wi = wall_at(pt)
        if not wi: continue
        t, (dx, dy), seg, a, b = wi
        p1 = X((pt[0]-dx*w/2, pt[1]-dy*w/2)); p2 = X((pt[0]+dx*w/2, pt[1]+dy*w/2))
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="3"/>'
                   % (p1[0], p1[1], p2[0], p2[1], '#c00' if kd == 'entrance' else '#08c'))
    out.append('</svg>')
    open(fname, 'w').write('\n'.join(out))

if __name__ == '__main__':
    sp, errs = check()
    render(sp, '/home/agent/work/dev/plan.svg')
