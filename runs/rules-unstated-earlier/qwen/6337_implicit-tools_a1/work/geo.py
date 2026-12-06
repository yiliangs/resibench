import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(DATA['outline'])


def core_poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)


CORES = [core_poly(c['polygon']) for c in DATA['cores']]
CORE_U = unary_union(CORES)


def wall_band(path, t):
    ls = LineString(path)
    if t <= 0:
        return ls.buffer(1e-9, cap_style=2, join_style=2)
    return ls.buffer(t / 2.0, cap_style=2, join_style=2)


def facade_band(t):
    return OUTLINE.difference(OUTLINE.buffer(-t, join_style=2))


def analyse(layout, verbose=True):
    """Return list of (label, area, poly) for each labelled space, plus report."""
    ft = layout['facade']
    walls = layout['walls']
    bands = [wall_band(w['path'], w['thickness']) for w in walls]
    solid = unary_union(bands + [facade_band(ft)] + CORES)
    free = OUTLINE.difference(solid)
    # zero-thickness walls act as separators: split free space by them
    zero = [LineString(w['path']) for w in walls if w['thickness'] == 0]
    pieces = list(free.geoms) if isinstance(free, MultiPolygon) else [free]
    if zero:
        zl = unary_union(zero)
        newpieces = []
        for p in pieces:
            try:
                sp = split(p, zl)
                newpieces.extend(list(sp.geoms))
            except Exception:
                # fallback: polygonize
                ring = unary_union([p.boundary, zl.intersection(p.buffer(0.001))])
                pp = [g for g in polygonize(ring) if p.contains(g.representative_point())]
                newpieces.extend(pp if pp else [p])
        pieces = newpieces
    res = []
    unl = []
    for p in pieces:
        if p.area < 0.02:
            continue
        lab = None
        for L in layout['labels']:
            if p.contains(Point(L['at'])):
                lab = L
                break
        if lab is None:
            unl.append(p)
        else:
            res.append((lab, p.area, p))
    return res, unl, pieces, solid


def unit_areas(res):
    d = {}
    for lab, a, p in res:
        u = lab.get('unit', 'public')
        d[u] = d.get(u, 0) + a
    return d


def render(layout, path='/home/agent/work/plan.svg', res=None):
    ft = layout['facade']
    minx, miny, maxx, maxy = OUTLINE.bounds
    S = 26
    W = int((maxx - minx) * S + 40)
    H = int((maxy - miny) * S + 40)

    def T(pt):
        return (20 + (pt[0] - minx) * S, H - 20 - (pt[1] - miny) * S)

    def pstr(poly):
        out = []
        rings = [poly.exterior] + list(poly.interiors)
        for r in rings:
            out.append('M ' + ' L '.join('%.1f,%.1f' % T(c) for c in r.coords) + ' Z')
        return ' '.join(out)

    colors = {0: '#cfe3f7', 1: '#d8f0d2', 2: '#fbe3c8', 3: '#efd6ef', 4: '#d6ecec', 'public': '#eeeeaa'}
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H)]
    s.append('<rect width="%d" height="%d" fill="white"/>' % (W, H))
    # grid every 5 m
    for gx in range(int(minx), int(maxx) + 2, 5):
        a, b = T((gx, miny)), T((gx, maxy))
        s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ddd" stroke-width="0.5"/>' % (a + b))
        s.append('<text x="%.1f" y="%.1f" font-size="9" fill="#888">%d</text>' % (a[0], H - 6, gx))
    for gy in range(int(miny), int(maxy) + 2, 5):
        a, b = T((minx, gy)), T((maxx, gy))
        s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ddd" stroke-width="0.5"/>' % (a + b))
        s.append('<text x="2" y="%.1f" font-size="9" fill="#888">%d</text>' % (a[1], gy))
    if res is None:
        res, unl, pieces, solid = analyse(layout)
    else:
        res, unl, pieces, solid = res
    for lab, a, p in res:
        c = colors.get(lab.get('unit', 'public'), '#eee')
        s.append('<path d="%s" fill="%s" stroke="none" fill-rule="evenodd"/>' % (pstr(p), c))
    for p in unl:
        s.append('<path d="%s" fill="#ffcccc" stroke="none" fill-rule="evenodd"/>' % pstr(p))
    # facade band
    fb = facade_band(ft)
    fbs = list(fb.geoms) if isinstance(fb, MultiPolygon) else [fb]
    for p in fbs:
        s.append('<path d="%s" fill="#444" stroke="none" fill-rule="evenodd"/>' % pstr(p))
    for w in layout['walls']:
        if w['thickness'] > 0:
            b = wall_band(w['path'], w['thickness'])
            bs = list(b.geoms) if isinstance(b, MultiPolygon) else [b]
            for p in bs:
                s.append('<path d="%s" fill="#333" stroke="none" fill-rule="evenodd"/>' % pstr(p))
        else:
            pts = ' '.join('%.1f,%.1f' % T(c) for c in w['path'])
            s.append('<polyline points="%s" fill="none" stroke="#0a0" stroke-width="1" stroke-dasharray="4,3"/>' % pts)
    for c, ct in zip(CORES, DATA['cores']):
        s.append('<path d="%s" fill="#999" stroke="#555" stroke-width="1" fill-rule="evenodd"/>' % pstr(c))
        rp = c.representative_point()
        x, y = T(rp.coords[0])
        s.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle" fill="#222">%s</text>' % (x, y, ct['type'][:5]))
    for d in layout['doors']:
        x, y = T(d['at'])
        col = '#d00' if d['kind'] == 'entrance' else '#06c'
        s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="2"/>' % (x, y, d['width'] * S / 2, col))
    for lab, a, p in res:
        rp = p.representative_point()
        x, y = T((lab['at'][0], lab['at'][1]))
        u = lab.get('unit', 'P')
        s.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle" fill="#111">%s u%s</text>' % (x, y, lab['type'], u))
        s.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle" fill="#555">%.1f</text>' % (x, y + 12, a))
    for p in unl:
        rp = p.representative_point()
        x, y = T(rp.coords[0])
        s.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle" fill="#a00">UNLAB %.1f</text>' % (x, y, p.area))
    s.append('</svg>')
    open(path, 'w').write('\n'.join(s))


def report(layout):
    res, unl, pieces, solid = analyse(layout)
    print('spaces:')
    for lab, a, p in res:
        print('  u%-6s %-10s %6.2f  at %s' % (lab.get('unit', 'pub'), lab['type'], a, lab['at']))
    print('unit totals:', {k: round(v, 2) for k, v in sorted(unit_areas(res).items(), key=lambda kv: str(kv[0]))})
    print('targets    :', {p['unit_index']: p['net_area'] for p in DATA['programme']})
    print('unlabelled :', [(round(p.area, 2), tuple(round(c, 2) for c in p.representative_point().coords[0])) for p in unl])
    render(layout, res=(res, unl, pieces, solid))
    return res
