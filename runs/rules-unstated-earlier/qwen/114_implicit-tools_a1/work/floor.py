import json, re, math
from shapely.geometry import Polygon, LineString, MultiLineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize
from shapely import affinity

SRC = open('/home/agent/work/prompt.md').read()
m = re.search(r'```json\n(.*?)\n```', SRC, re.S)
DATA = json.loads(m.group(1))
OUTLINE = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [(c['type'], core_poly(c)) for c in DATA['cores']]

def wall_band(w):
    t = w['thickness']
    if t <= 0:
        return None
    return LineString(w['path']).buffer(t / 2.0, cap_style=2, join_style=2)

def build(layout):
    facade = layout['facade']
    inner = OUTLINE.buffer(-facade)
    bands = [b for b in (wall_band(w) for w in layout['walls']) if b is not None]
    solids = unary_union(bands + [p for _, p in CORES])
    region = inner.difference(solids)
    for w in layout['walls']:
        if w['thickness'] <= 0:
            region = region.difference(LineString(w['path']).buffer(0.004, cap_style=2))
    faces = list(region.geoms) if region.geom_type == 'MultiPolygon' else [region]
    faces = [f for f in faces if f.area > 0.02]
    # merge faces that belong together? keep raw; assign labels
    labeled = []
    for f in faces:
        lab = None
        for L in layout['labels']:
            if f.covers(Point(L['at'])):
                lab = L
                break
        labeled.append((f, lab))
    return labeled, region, solids

def unit_areas(layout):
    labeled, _, _ = build(layout)
    areas = {}
    rooms = {}
    unused = 0.0
    for f, lab in labeled:
        if lab is None:
            unused += f.area
            continue
        key = lab.get('unit', 'public')
        areas[key] = areas.get(key, 0) + f.area
        rooms.setdefault(key, []).append((lab['type'], round(f.area, 2)))
    return areas, rooms, unused

def door_sides(layout, d):
    # find wall whose band contains door point
    p = Point(d['at'])
    best = None
    for w in layout['walls']:
        ls = LineString(w['path'])
        dist = ls.distance(p)
        t = max(w['thickness'], 0.02)
        if dist <= t / 2 + 0.02:
            if best is None or dist < best[0]:
                best = (dist, w, ls)
    if best is None:
        return ('NOWALL', None, None)
    _, w, ls = best
    # local direction at nearest point
    s = ls.project(p)
    a = ls.interpolate(max(0, s - 0.05))
    b = ls.interpolate(min(ls.length, s + 0.05))
    dx, dy = b.x - a.x, b.y - a.y
    n = math.hypot(dx, dy)
    if n == 0:
        return ('BAD', None, None)
    nx, ny = -dy / n, dx / n
    off = max(w['thickness'], 0.02) / 2 + 0.12
    p1 = Point(p.x + nx * off, p.y + ny * off)
    p2 = Point(p.x - nx * off, p.y - ny * off)
    labeled, _, _ = build(layout)
    def find(pt):
        for f, lab in labeled:
            if f.covers(pt):
                return lab
        return None
    return (w, find(p1), find(p2))

def labname(lab):
    if lab is None:
        return 'UNUSED'
    u = lab.get('unit')
    return f"{lab['type']}" + (f"/u{u}" if u is not None else '/pub')

PALETTE = ['#f4a259', '#5b8e7d', '#bc4b51', '#8cb369', '#5f6caf', '#e0aaff', '#f2cc8f', '#81b29a']
TYPECOL = {'corridor': '#dddddd', 'bathroom': '#9ad1d4', 'kitchen': '#f7ede2', 'storeroom': '#d5c6e0'}

def render(layout, path, faces=True):
    s = 22.0
    minx, miny, maxx, maxy = OUTLINE.bounds
    W = (maxx - minx) * s + 40
    H = (maxy - miny) * s + 40
    def X(x): return (x - minx) * s + 20
    def Y(y): return (maxy - y) * s + 20
    def pts(coords):
        return ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in coords)
    def poly_svg(poly, fill, stroke='none', sw=0, opacity=1.0):
        out = [f'<polygon points="{pts(poly.exterior.coords)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" fill-opacity="{opacity}"/>']
        for h in poly.interiors:
            out.append(f'<polygon points="{pts(h.coords)}" fill="white"/>')
        return ''.join(out)
    el = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}"><rect width="100%" height="100%" fill="white"/>']
    el.append(poly_svg(OUTLINE, '#eeeeee', '#333', 1))
    if layout is not None:
        inner = OUTLINE.buffer(-layout['facade'])
        band = OUTLINE.difference(inner)
        el.append(poly_svg(band, '#999999'))
        labeled, region, solids = build(layout)
        if faces:
            for f, lab in labeled:
                if lab is None:
                    col = '#ffffff'
                elif lab['type'] == 'corridor' and lab.get('unit') is None:
                    col = '#cfcfcf'
                elif lab.get('unit') is not None:
                    col = PALETTE[lab['unit'] % len(PALETTE)]
                else:
                    col = TYPECOL.get(lab['type'], '#eee')
                el.append(poly_svg(f, col, '#666', 0.5, 0.85))
        for w in layout['walls']:
            t = w['thickness']
            if t > 0:
                el.append(poly_svg(wall_band(w), '#222'))
            else:
                el.append(f'<polyline points="{pts(w["path"])}" fill="none" stroke="#22aa22" stroke-width="1.5" stroke-dasharray="4,3"/>')
        for L in layout['labels']:
            x, y = L['at']
            u = L.get('unit')
            txt = L['type'][:4] + (str(u) if u is not None else 'P')
            el.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="11" font-family="sans-serif" text-anchor="middle" fill="#000">{txt}</text>')
        for d in layout['doors']:
            x, y = d['at']
            col = '#cc0000' if d['kind'] == 'entrance' else '#0066cc'
            el.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4" fill="{col}"/>')
    for typ, p in CORES:
        col = {'staircase': '#444444', 'elevator': '#666699', 'shaft': '#887766'}[typ]
        el.append(poly_svg(p, col))
        c = p.centroid
        el.append(f'<text x="{X(c.x):.1f}" y="{Y(c.y):.1f}" font-size="9" font-family="sans-serif" text-anchor="middle" fill="#fff">{typ[:2]}</text>')
    # grid every 5 m
    for gx in range(0, int(maxx) + 1, 5):
        el.append(f'<line x1="{X(gx):.1f}" y1="{Y(miny):.1f}" x2="{X(gx):.1f}" y2="{Y(maxy):.1f}" stroke="#bbb" stroke-width="0.4"/>')
        el.append(f'<text x="{X(gx):.1f}" y="{Y(miny)+12:.1f}" font-size="9" fill="#666">{gx}</text>')
    for gy in range(0, int(maxy) + 1, 5):
        el.append(f'<line x1="{X(minx):.1f}" y1="{Y(gy):.1f}" x2="{X(maxx):.1f}" y2="{Y(gy):.1f}" stroke="#bbb" stroke-width="0.4"/>')
        el.append(f'<text x="{X(minx)-14:.1f}" y="{Y(gy):.1f}" font-size="9" fill="#666">{gy}</text>')
    el.append('</svg>')
    open(path, 'w').write(''.join(el))

def render_png(layout, path, s=18.0):
    from raster import Canvas, hx
    minx, miny, maxx, maxy = OUTLINE.bounds
    W = int((maxx - minx) * s) + 40
    H = int((maxy - miny) * s) + 40
    def X(x): return (x - minx) * s + 20
    def Y(y): return (maxy - y) * s + 20
    def pts(coords): return [(X(x), Y(y)) for x, y in coords]
    cv = Canvas(W, H)
    cv.fill_poly(pts(OUTLINE.exterior.coords), hx('#f0f0f0'))
    if layout is not None:
        inner = OUTLINE.buffer(-layout['facade'])
        for g in (inner.geoms if inner.geom_type == 'MultiPolygon' else [inner]):
            cv.fill_poly(pts(g.exterior.coords), (255, 255, 255))
        labeled, region, solids = build(layout)
        for f, lab in labeled:
            if lab is None:
                col = hx('#ffffff')
            elif lab['type'] == 'corridor' and lab.get('unit') is None:
                col = hx('#cfcfcf')
            elif lab.get('unit') is not None:
                col = hx(PALETTE[lab['unit'] % len(PALETTE)])
            else:
                col = hx(TYPECOL.get(lab['type'], '#eeeeee'))
            cv.fill_poly(pts(f.exterior.coords), col)
            for h in f.interiors:
                cv.fill_poly(pts(h.coords), (255, 255, 255))
        for w in layout['walls']:
            if w['thickness'] > 0:
                b = wall_band(w)
                for g in (b.geoms if b.geom_type == 'MultiPolygon' else [b]):
                    cv.fill_poly(pts(g.exterior.coords), (30, 30, 30))
            else:
                cv.line(pts(w['path']), (0, 160, 0), 1)
    for typ, p in CORES:
        col = {'staircase': (70, 70, 70), 'elevator': (100, 100, 160), 'shaft': (140, 120, 100)}[typ]
        cv.fill_poly(pts(p.exterior.coords), col)
    if layout is not None:
        for L in layout['labels']:
            x, y = L['at']
            u = L.get('unit')
            txt = L['type'][0] + (str(u) if u is not None else 'P')
            cv.text(int(X(x)) - 8, int(Y(y)) - 5, txt, (0, 0, 0), 2)
        for d in layout['doors']:
            x, y = d['at']
            col = (200, 0, 0) if d['kind'] == 'entrance' else (0, 80, 220)
            cv.disk(X(x), Y(y), 4, col)
    for gx in range(0, int(maxx) + 1, 5):
        cv.line([(X(gx), Y(miny)), (X(gx), Y(maxy))], (200, 200, 200), 1)
        cv.text(int(X(gx)) + 2, int(Y(miny)) + 4, str(gx), (120, 120, 120), 1)
    for gy in range(0, int(maxy) + 1, 5):
        cv.line([(X(minx), Y(gy)), (X(maxx), Y(gy))], (200, 200, 200), 1)
        cv.text(int(X(minx)) - 16, int(Y(gy)) - 3, str(gy), (120, 120, 120), 1)
    cv.save(path)

def report(layout):
    areas, rooms, unused = unit_areas(layout)
    print('AREAS:', {k: round(v, 2) for k, v in sorted(areas.items(), key=lambda kv: str(kv[0]))})
    for k in sorted(rooms, key=str):
        print(' unit', k, sorted(rooms[k]))
    print('unused: %.2f' % unused)
    print('DOORS:')
    for d in layout['doors']:
        w, l1, l2 = door_sides(layout, d)
        print(' ', d['kind'], d['at'], '->', labname(l1), '|', labname(l2))

if __name__ == '__main__':
    render_png(None, '/home/agent/work/base.png')
    print('plate', OUTLINE.area, 'bounds', OUTLINE.bounds)
    for t, p in CORES:
        print(t, round(p.area, 2), [round(v, 2) for v in p.bounds])
