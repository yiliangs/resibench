import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union, polygonize
from shapely import affinity

INP = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(INP['outline'])


def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)


CORES = [core_poly(c) for c in INP['cores']]


def usable(facade):
    return OUTLINE.buffer(-facade, join_style=2)


def wall_band(w):
    t = w['thickness']
    ls = LineString(w['path'])
    if t <= 0:
        return ls
    return ls.buffer(t / 2.0, cap_style=2, join_style=2)


def faces(layout):
    """planar faces of usable interior after walls and cores"""
    f = layout['facade']
    inner = usable(f)
    lines = [inner.boundary]
    bands = []
    for w in layout['walls']:
        b = wall_band(w)
        if w['thickness'] > 0:
            bands.append(b)
            lines.append(b.boundary)
        else:
            lines.append(b)
    for c in CORES:
        lines.append(c.boundary)
    merged = unary_union(lines)
    polys = list(polygonize(merged))
    out = []
    for p in polys:
        rp = p.representative_point()
        if not inner.contains(rp):
            continue
        if any(b.contains(rp) for b in bands):
            continue
        if any(c.contains(rp) for c in CORES):
            continue
        out.append(p)
    return out


def evaluate(layout, verbose=True):
    fs = faces(layout)
    labels = layout['labels']
    assigned = {}
    problems = []
    for i, p in enumerate(fs):
        hits = [l for l in labels if p.contains(Point(l['at']))]
        if len(hits) > 1:
            problems.append('face %d has %d labels: %s' % (i, len(hits), hits))
        if hits:
            assigned[i] = hits[0]
    labelled_pts = set()
    for i, l in assigned.items():
        labelled_pts.add(id(l))
    for l in labels:
        if id(l) not in labelled_pts:
            problems.append('label labels nothing: %s' % l)
    unit_area = {}
    rows = []
    for i, p in enumerate(fs):
        l = assigned.get(i)
        a = p.area
        if l is None:
            rows.append((i, 'UNUSED', None, a, p.representative_point()))
            continue
        u = l.get('unit')
        rows.append((i, l['type'], u, a, p.representative_point()))
        if u is not None and l['type'] != 'balcony':
            unit_area[u] = unit_area.get(u, 0) + a
    if verbose:
        for i, t, u, a, rp in sorted(rows, key=lambda r: (r[2] is None, r[2], -r[3])):
            print('face %3d %-10s unit=%-4s %7.2f  at (%.2f, %.2f)' % (i, t, u, a, rp.x, rp.y))
        print('--- unit areas ---')
        for pr in INP['programme']:
            u = pr['unit_index']
            got = unit_area.get(u, 0)
            print('unit %d target %.1f got %.2f  diff %+.2f (%+.1f%%)' % (
                u, pr['net_area'], got, got - pr['net_area'], 100 * (got - pr['net_area']) / pr['net_area']))
        unused = sum(r[3] for r in rows if r[1] == 'UNUSED')
        print('unused floor: %.2f' % unused)
        for p in problems:
            print('PROBLEM:', p)
    return fs, assigned, unit_area, problems


def door_sides(layout, fs, d):
    """find faces on both sides of a door"""
    p = Point(d['at'])
    # find wall whose band/line contains point
    cand = []
    for w in layout['walls']:
        ls = LineString(w['path'])
        if ls.distance(p) < max(w['thickness'] / 2, 0.02) + 1e-9:
            cand.append((ls.distance(p), w))
    if not cand:
        return None, None, 'no wall at door %s' % d
    cand.sort(key=lambda c: c[0])
    w = cand[0][1]
    ls = LineString(w['path'])
    s = ls.project(p)
    # tangent
    eps = 0.01
    a = ls.interpolate(max(0, s - eps))
    b = ls.interpolate(min(ls.length, s + eps))
    tx, ty = b.x - a.x, b.y - a.y
    n = math.hypot(tx, ty)
    tx, ty = tx / n, ty / n
    nx, ny = -ty, tx
    off = max(w['thickness'] / 2, 0.0) + 0.06
    res = []
    for sgn in (1, -1):
        q = Point(d['at'][0] + sgn * nx * off, d['at'][1] + sgn * ny * off)
        hit = None
        for i, f in enumerate(fs):
            if f.contains(q):
                hit = i
                break
        if hit is None:
            for ci, c in enumerate(CORES):
                if c.contains(q):
                    hit = ('core', ci)
                    break
        res.append(hit)
    return res[0], res[1], None


def connectivity(layout, fs, assigned, verbose=True):
    import collections
    adj = collections.defaultdict(set)
    msgs = []
    # open plan: zero-thickness walls connect the two spaces without a door
    for w in layout['walls']:
        if w['thickness'] > 0:
            continue
        ls = LineString(w['path'])
        n = max(2, int(ls.length / 0.2))
        for k in range(n + 1):
            p = ls.interpolate(k / n, normalized=True)
            a = ls.interpolate(max(0.0, ls.project(p) - 0.01))
            b = ls.interpolate(min(ls.length, ls.project(p) + 0.01))
            tx, ty = b.x - a.x, b.y - a.y
            nn = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / nn, tx / nn
            hits = []
            for sgn in (1, -1):
                q = Point(p.x + sgn * nx * 0.05, p.y + sgn * ny * 0.05)
                for i, f in enumerate(fs):
                    if f.contains(q):
                        hits.append(i)
                        break
            if len(hits) == 2:
                adj[hits[0]].add(hits[1])
                adj[hits[1]].add(hits[0])
    for d in layout['doors']:
        a, b, err = door_sides(layout, fs, d)
        if err:
            msgs.append(err)
            continue
        if a is None or b is None:
            msgs.append('door %s side missing (%s,%s)' % (d['at'], a, b))
        if a is not None and b is not None:
            adj[a].add(b)
            adj[b].add(a)
        # opening must fit inside the wall segment and not cross other walls
    # unit integrity: rooms of a unit must be connected without leaving the unit
    for pr in INP['programme']:
        u = pr['unit_index']
        ids = [i for i, l in assigned.items() if l.get('unit') == u]
        if not ids:
            msgs.append('unit %d has no rooms' % u)
            continue
        seen = {ids[0]}
        stack = [ids[0]]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if isinstance(y, int) and y in ids and y not in seen:
                    seen.add(y)
                    stack.append(y)
        if len(seen) != len(ids):
            msgs.append('unit %d rooms not internally connected: %s' % (
                u, [assigned[i]['type'] for i in ids if i not in seen]))
        # entrance
        ent = [d for d in layout['doors'] if d['kind'] == 'entrance']
        ok = False
        for d in ent:
            a, b, err = door_sides(layout, fs, d)
            for x, y in ((a, b), (b, a)):
                if isinstance(x, int) and x in ids:
                    if isinstance(y, tuple) and y[0] == 'core':
                        ok = True
                    elif isinstance(y, int) and assigned.get(y, {}).get('unit') is None and assigned.get(y, {}).get('type') == 'corridor':
                        ok = True
        if not ok:
            msgs.append('unit %d has no entrance door to public corridor/staircase' % u)
    # every room needs a door
    for i, l in assigned.items():
        if not adj[i]:
            msgs.append('space %s unit=%s has no door' % (l['type'], l.get('unit')))
    # public corridors reach a staircase
    pub = [i for i, l in assigned.items() if l.get('unit') is None and l['type'] == 'corridor']
    for i in pub:
        seen = {i}
        stack = [i]
        reach_core = False
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if isinstance(y, tuple):
                    if INP['cores'][y[1]]['type'] == 'staircase':
                        reach_core = True
                    continue
                if y in seen:
                    continue
                if assigned.get(y, {}).get('unit') is None:
                    seen.add(y)
                    stack.append(y)
        if not reach_core:
            msgs.append('public corridor face %d does not reach a staircase' % i)
    if verbose:
        for m in msgs:
            print('CONNECT:', m)
    return msgs


SVG_COLORS = {'living': '#ffd9a0', 'kitchen': '#ffe9b0', 'dining': '#ffe0c0',
              'bedroom': '#c9e2ff', 'bathroom': '#bfe8e0', 'corridor': '#e8e8e8',
              'storeroom': '#ddd0c0', 'balcony': '#d8f0c0'}


def svg(layout, fs, assigned, path='/home/agent/work/layout.svg', scale=22):
    minx, miny, maxx, maxy = OUTLINE.bounds
    W = int((maxx - minx) * scale + 40)
    H = int((maxy - miny) * scale + 40)

    def T(x, y):
        return (x - minx) * scale + 20, H - ((y - miny) * scale + 20)

    def poly_pts(p):
        return ' '.join('%.1f,%.1f' % T(x, y) for x, y in p)

    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">' % (W, H)]
    s.append('<rect width="%d" height="%d" fill="white"/>' % (W, H))
    s.append('<polygon points="%s" fill="#f4f4f4" stroke="#333" stroke-width="1"/>' % poly_pts(OUTLINE.exterior.coords))
    inner = usable(layout['facade'])
    for g in ([inner] if inner.geom_type == 'Polygon' else inner.geoms):
        s.append('<polygon points="%s" fill="#ffffff" stroke="none"/>' % poly_pts(g.exterior.coords))
    for i, f in enumerate(fs):
        l = assigned.get(i)
        col = '#ffffff' if l is None else SVG_COLORS.get(l['type'], '#eee')
        if l is not None and l.get('unit') is None:
            col = '#cfcfcf'
        s.append('<polygon points="%s" fill="%s" stroke="#999" stroke-width="0.5"/>' % (poly_pts(f.exterior.coords), col))
        rp = f.representative_point()
        tx, ty = T(rp.x, rp.y)
        if l:
            txt = '%s%s %.1f' % (l['type'][:4], '' if l.get('unit') is None else l['unit'], f.area)
        else:
            txt = '?%.1f' % f.area
        s.append('<text x="%.1f" y="%.1f" font-size="9" text-anchor="middle" fill="#222">%s</text>' % (tx, ty, txt))
    for w in layout['walls']:
        if w['thickness'] <= 0:
            s.append('<polyline points="%s" fill="none" stroke="#4a4" stroke-width="1" stroke-dasharray="4,3"/>' % poly_pts(w['path']))
        else:
            b = wall_band(w)
            for g in ([b] if b.geom_type == 'Polygon' else b.geoms):
                s.append('<polygon points="%s" fill="#333"/>' % poly_pts(g.exterior.coords))
    for c in CORES:
        s.append('<polygon points="%s" fill="#888" stroke="#000"/>' % poly_pts(c.exterior.coords))
    for d in layout['doors']:
        x, y = T(*d['at'])
        col = '#c00' if d['kind'] == 'entrance' else '#06c'
        s.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>' % (x, y, col))
    # grid every 5 m
    for gx in range(0, int(maxx) + 1, 5):
        x1, y1 = T(gx, miny)
        x2, y2 = T(gx, maxy)
        s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#09c" stroke-width="0.3"/>' % (x1, y1, x2, y2))
        s.append('<text x="%.1f" y="%.1f" font-size="9" fill="#09c">%d</text>' % (x1, y1 + 12, gx))
    for gy in range(0, int(maxy) + 1, 5):
        x1, y1 = T(minx, gy)
        x2, y2 = T(maxx, gy)
        s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#09c" stroke-width="0.3"/>' % (x1, y1, x2, y2))
        s.append('<text x="%.1f" y="%.1f" font-size="9" fill="#09c">%d</text>' % (x1 - 16, y1, gy))
    s.append('</svg>')
    open(path, 'w').write('\n'.join(s))


if __name__ == '__main__':
    print('plate', OUTLINE.area, 'bounds', OUTLINE.bounds)
    for f in (0.2, 0.25, 0.3):
        print('facade', f, 'usable', usable(f).area)
    for i, c in enumerate(CORES):
        print('core', i, INP['cores'][i]['type'], round(c.area, 2), c.bounds)
    u = usable(0.3)
    free = u.difference(unary_union(CORES))
    print('usable minus cores', free.area)
    print('programme total', sum(p['net_area'] for p in INP['programme']))
    # zone areas: cut at staircase bands
    for name, ylo, yhi in [('south', -1, 12.13), ('lower-mid', 12.13, 15.5), ('mid', 15.5, 30.76), ('upper-mid', 30.76, 34.4), ('north', 34.4, 42)]:
        z = free.intersection(box(-5, ylo, 30, yhi))
        print(name, round(z.area, 2))
