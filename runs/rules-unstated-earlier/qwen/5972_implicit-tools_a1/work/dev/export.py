"""Export to world coordinates and re-verify the rounded artefact."""
import json, math, collections
from shapely.geometry import Polygon, LineString, Point, shape
from shapely.ops import unary_union, split
import build as B
from geom import DATA, to_xy, poly

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

def make():
    walls = [{'path': [r2(to_xy(p)) for p in pts], 'thickness': round(t, 2)} for pts, t in B.W]
    labels = []
    for pt, typ, un in B.L:
        d = {'at': r2(to_xy(pt)), 'type': typ}
        if un is not None:
            d['unit'] = un
        labels.append(d)
    doors = [{'at': r2(to_xy(pt)), 'width': round(w, 2), 'kind': k} for pt, w, k in B.D]
    return {'facade': 0.3, 'walls': walls, 'labels': labels, 'doors': doors}

# ------------------------------------------------------------------ verifier
def verify(obj, verbose=True):
    out = poly(DATA['outline'])
    cores = unary_union([poly(c['polygon']) for c in DATA['cores']])
    inner = out.buffer(-obj['facade'], join_style=2)
    solid, zero = [], []
    for w in obj['walls']:
        ls = LineString(w['path'])
        if w['thickness'] > 0:
            solid.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
        else:
            zero.append(ls)
    reg = inner.difference(cores).difference(unary_union(solid))
    parts = list(reg.geoms if reg.geom_type == 'MultiPolygon' else [reg])
    for ln in zero:
        nxt = []
        for g in parts:
            nxt.extend(split(g, ln).geoms if g.intersects(ln) else [g])
        parts = nxt
    sp = parts
    def find(p):
        for i, g in enumerate(sp):
            if g.covers(Point(p)):
                return i
        return None
    owner, kind = {}, {}
    errs = []
    for l in obj['labels']:
        i = find(l['at'])
        if i is None:
            errs.append('label %s in no space' % l); continue
        if i in owner:
            errs.append('two labels in one space: %s' % l)
        owner[i] = l.get('unit'); kind[i] = l['type']
    unlab = [(i, g.area) for i, g in enumerate(sp) if i not in owner]
    tgt = {p['unit_index']: (p['net_area'], p['rooms']) for p in DATA['programme']}
    units = collections.defaultdict(list)
    for i, un in owner.items():
        if un is not None:
            units[un].append((kind[i], sp[i].area, i))
    if verbose:
        print('spaces %d labelled %d unlabelled %d (area %.4f, max %.4f)' %
              (len(sp), len(owner), len(unlab), sum(a for _, a in unlab),
               max([a for _, a in unlab] or [0])))
    tot = 0
    for un in sorted(units):
        rs = units[un]; a = sum(x[1] for x in rs); tot += a
        nb = sum(1 for t, _, _ in rs if t == 'bedroom')
        nl = sum(1 for t, _, _ in rs if t == 'living')
        nk = sum(1 for t, _, _ in rs if t == 'kitchen')
        need = round(tgt[un][1] - 1.5)
        if not (nb == need and nl == 1 and nk == 1):
            errs.append('unit %d room mix b%d l%d k%d (need b%d)' % (un, nb, nl, nk, need))
        if verbose:
            print('unit %d net %7.2f / %3d  %+5.2f%%  %s' %
                  (un, a, tgt[un][0], 100*(a-tgt[un][0])/tgt[un][0],
                   ' '.join('%s=%.1f' % (t, ar) for t, ar, _ in sorted(rs))))
    if verbose:
        print('total %.2f / 558' % tot)
        print('public corridors: %s' % ['%.2f' % sp[i].area for i in owner if owner[i] is None])

    # daylight: living / bedroom / kitchen must touch the facade band
    band = out.difference(inner)
    for i, un in owner.items():
        if un is None or kind[i] not in ('living', 'bedroom', 'kitchen'):
            continue
        if sp[i].distance(band) > 0.02:
            errs.append('unit %d %s has no facade' % (un, kind[i]))
        if sp[i].intersection(band.buffer(0.001)).length < 0.8:
            errs.append('unit %d %s facade contact too short' % (un, kind[i]))

    # doors
    def wall_at(p):
        for w in obj['walls']:
            pts = w['path']
            for a, b in zip(pts, pts[1:]):
                seg = LineString([a, b])
                if seg.distance(Point(p)) < 0.02:
                    dx, dy = b[0]-a[0], b[1]-a[1]
                    n = math.hypot(dx, dy)
                    return w['thickness'], (dx/n, dy/n), seg
        return None
    adj = collections.defaultdict(set)
    for d in obj['doors']:
        pt, w, kd = d['at'], d['width'], d['kind']
        wi = wall_at(pt)
        if wi is None:
            errs.append('door %s not on wall' % pt); continue
        t, (dx, dy), seg = wi
        off = t/2 + 0.06
        i1 = find((pt[0]-dy*off, pt[1]+dx*off)); i2 = find((pt[0]+dy*off, pt[1]-dx*off))
        if i1 is None or i2 is None or i1 == i2:
            errs.append('door %s bad adjacency' % pt); continue
        for s in (-1, 1):
            e = (pt[0]+s*dx*w/2, pt[1]+s*dy*w/2)
            if seg.distance(Point(e)) > 0.02:
                errs.append('door %s overruns wall' % pt)
            if find((e[0]-dy*off, e[1]+dx*off)) != i1 or find((e[0]+dy*off, e[1]-dx*off)) != i2:
                errs.append('door %s opening crosses space' % pt)
        u1, u2 = owner.get(i1, 'X'), owner.get(i2, 'X')
        if kd == 'entrance':
            if not ((u1 is None) != (u2 is None)):
                errs.append('entrance %s wrong sides %s/%s' % (pt, u1, u2))
            if w < 0.9:
                errs.append('entrance %s too narrow %.2f' % (pt, w))
        elif u1 != u2:
            errs.append('room door %s crosses units' % pt)
        adj[i1].add(i2); adj[i2].add(i1)
    for ln in zero:
        a, b = ln.coords[0], ln.coords[-1]
        dx, dy = b[0]-a[0], b[1]-a[1]
        n = math.hypot(dx, dy); dx, dy = dx/n, dy/n
        for k in range(1, 20):
            p = ln.interpolate(k/20, normalized=True)
            i1 = find((p.x-dy*0.06, p.y+dx*0.06)); i2 = find((p.x+dy*0.06, p.y-dx*0.06))
            if i1 is not None and i2 is not None:
                adj[i1].add(i2); adj[i2].add(i1)
    for un in sorted(units):
        rooms = [i for _, _, i in units[un]]
        ent = [i for i in rooms if any(owner.get(j, 'x') is None for j in adj[i])]
        if not ent:
            errs.append('unit %d no entrance' % un); continue
        seen, stack = {ent[0]}, [ent[0]]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if owner.get(y, 'x') == un and y not in seen:
                    seen.add(y); stack.append(y)
        if len(seen) != len(rooms):
            errs.append('unit %d unreachable rooms %s' % (un, [kind[i] for i in rooms if i not in seen]))
    # cores must stay clear
    for i, g in enumerate(sp):
        if g.intersection(cores).area > 0.01:
            errs.append('space %d overlaps core by %.3f' % (i, g.intersection(cores).area))
    if verbose:
        if errs:
            for e in errs:
                print('  !!', e)
        else:
            print('ALL CHECKS OK')
    return sp, owner, kind, errs

if __name__ == '__main__':
    obj = make()
    json.dump(obj, open('/home/agent/work/layout.json', 'w'), separators=(',', ':'))
    print('wrote layout.json  walls=%d labels=%d doors=%d' %
          (len(obj['walls']), len(obj['labels']), len(obj['doors'])))
    sp, owner, kind, errs = verify(json.load(open('/home/agent/work/layout.json')))
