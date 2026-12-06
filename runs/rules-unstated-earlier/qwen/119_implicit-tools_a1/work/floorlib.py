import json, re, math
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

INPUT = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(INPUT['outline'])
CORES = [(c['type'], Polygon(c['polygon']) if isinstance(c['polygon'], list) else Polygon(c['polygon']['exterior'], c['polygon']['holes'])) for c in INPUT['cores']]
PROG = INPUT['programme']

def load_layout(path='/home/agent/work/layout.json'):
    return json.load(open(path))

def wall_band(w):
    p = LineString(w['path'])
    t = w['thickness']
    if t <= 0:
        return None
    return p.buffer(t/2.0, cap_style=2, join_style=2)

def build(layout, with_doors=False):
    facade = layout['facade']
    inner = OUTLINE.buffer(-facade, join_style=2)
    bands = [wall_band(w) for w in layout['walls'] if w['thickness'] > 0]
    zero = [LineString(w['path']) for w in layout['walls'] if w['thickness'] <= 0]
    cores = [g for _, g in CORES]
    solid = unary_union(bands + cores)
    if with_doors:
        cuts = []
        for d in layout['doors']:
            seg = door_segment(layout, d)
            if seg is not None:
                cuts.append(seg)
        if cuts:
            solid = solid.difference(unary_union(cuts))
    rem = inner.difference(solid)
    if zero:
        zl = unary_union([z.intersection(rem) for z in zero])
        lines = [inner.boundary]
        lines += [g for g in (zl.geoms if hasattr(zl, 'geoms') else [zl]) if g.length > 1e-9]
        # also include solid boundaries so faces align
        faces = [p for p in polygonize(unary_union(lines)) if rem.covers(p.representative_point())]
        # polygonize with only inner boundary + zero lines may create faces crossing solids; filter by covers
        spaces = []
        for f in faces:
            inter = f.intersection(rem)
            if inter.area > 1e-6:
                if inter.geom_type == 'Polygon':
                    spaces.append(inter)
                elif hasattr(inter, 'geoms'):
                    spaces += [g for g in inter.geoms if g.geom_type == 'Polygon' and g.area > 1e-6]
    else:
        spaces = [g for g in (rem.geoms if hasattr(rem, 'geoms') else [rem]) if g.geom_type == 'Polygon' and g.area > 1e-6]
    return inner, spaces

def door_segment(layout, d, extra=0.06):
    pt = Point(d['at'])
    best = None
    for w in layout['walls']:
        ls = LineString(w['path'])
        dist = ls.distance(pt)
        if dist < 0.12 and (best is None or dist < best[0]):
            best = (dist, w, ls)
    if best is None:
        return None
    _, w, ls = best
    # find direction at nearest point
    proj = ls.project(pt)
    eps = 0.01
    a = ls.interpolate(max(0, proj - eps))
    b = ls.interpolate(min(ls.length, proj + eps))
    dx, dy = b.x - a.x, b.y - a.y
    L = math.hypot(dx, dy)
    dx, dy = dx / L, dy / L
    hw = d['width'] / 2.0
    t = max(w['thickness'], 0.0) + extra
    cx, cy = d['at']
    p1 = (cx - dx * hw - dy * t / 2, cy - dy * hw + dx * t / 2)
    p2 = (cx + dx * hw - dy * t / 2, cy + dy * hw + dx * t / 2)
    p3 = (cx + dx * hw + dy * t / 2, cy + dy * hw - dx * t / 2)
    p4 = (cx - dx * hw + dy * t / 2, cy - dy * hw - dx * t / 2)
    return Polygon([p1, p2, p3, p4])

def label_spaces(layout, spaces):
    out = []
    for lab in layout['labels']:
        pt = Point(lab['at'])
        hit = None
        for s in spaces:
            if s.covers(pt):
                hit = s
                break
        out.append((lab, hit))
    return out

def facade_contact(inner, poly):
    # robust: area of facade band reached by buffering the room outward
    band = OUTLINE.difference(inner)
    a = poly.buffer(0.1).intersection(band).area
    return a / 0.1

def check(layout, verbose=True):
    inner, spaces = build(layout, with_doors=False)
    ls = label_spaces(layout, spaces)
    report = {'units': {}, 'problems': []}
    used = set()
    for lab, s in ls:
        if s is None:
            report['problems'].append(f"label {lab} hits no space")
            continue
        used.add(id(s))
        u = lab.get('unit')
        a = s.area
        fc = facade_contact(inner, s)
        report['units'].setdefault(u, []).append((lab['type'], round(a, 2), round(fc, 2), lab['at']))
    # unlabeled spaces
    unlab = [(round(s.area, 2), s.representative_point().coords[0]) for s in spaces if id(s) not in used and s.area > 0.5]
    report['unlabeled'] = sorted(unlab, reverse=True)
    # unit totals
    for u, rooms in report['units'].items():
        tot = sum(r[1] for r in rooms)
        report.setdefault('totals', {})[u] = round(tot, 2)
    # demising: unit rooms vs cores distance
    for lab, s in ls:
        if s is None or lab.get('unit') is None:
            continue
        for ct, cg in CORES:
            if s.distance(cg) < 0.04:
                report['problems'].append(f"unit {lab['unit']} {lab['type']} touches {ct} core (no wall)")
    # connectivity with doors
    inner2, spaces2 = build(layout, with_doors=True)
    # map original labeled spaces to door-open components
    comp_of = {}
    for i, s2 in enumerate(spaces2):
        for lab, s in ls:
            if s is not None and s2.covers(s.representative_point()):
                comp_of[(lab.get('unit'), lab['type'], tuple(lab['at']))] = i
    # group components
    groups = {}
    for k, i in comp_of.items():
        groups.setdefault(i, []).append(k)
    report['door_groups'] = [[list(map(str, k)) for k in v] for v in groups.values()]
    if verbose:
        print(json.dumps(report, indent=1, default=str))
    return report, inner, spaces, ls

UNIT_COLORS = {0: '#f4a9a8', 1: '#a8c8f4', 2: '#b8e0a8', 3: '#f4d9a8', 4: '#d3b8f4', 5: '#a8e8e0', None: '#e8e8e8'}

def render(layout, path='/home/agent/work/plan.svg', show_areas=True):
    inner, spaces = build(layout, with_doors=False)
    ls = label_spaces(layout, spaces)
    scale = 22
    W = 56 * scale
    H = 31 * scale
    def T(x, y):
        return (x * scale, H - y * scale)
    def pts(coords):
        return ' '.join(f'{x*scale:.1f},{H-y*scale:.1f}' for x, y in coords)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="white"/>']
    # facade band
    svg.append(f'<polygon points="{pts(OUTLINE.exterior.coords)}" fill="#c9c9c9"/>')
    svg.append(f'<polygon points="{pts(inner.exterior.coords)}" fill="white"/>')
    # spaces
    for lab, s in ls:
        if s is None:
            continue
        col = UNIT_COLORS.get(lab.get('unit'), '#eeeeee')
        svg.append(f'<polygon points="{pts(s.exterior.coords)}" fill="{col}" stroke="#888" stroke-width="0.5"/>')
    # unlabeled
    used = {id(s) for _, s in ls if s is not None}
    for s in spaces:
        if id(s) not in used:
            svg.append(f'<polygon points="{pts(s.exterior.coords)}" fill="#ffffff" stroke="#bbb" stroke-width="0.5" stroke-dasharray="3,2"/>')
    # cores
    for ct, cg in CORES:
        svg.append(f'<polygon points="{pts(cg.exterior.coords)}" fill="#777" stroke="#333" stroke-width="1"/>')
        c = cg.representative_point()
        x, y = T(c.x, c.y)
        svg.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="10" text-anchor="middle" fill="white">{ct[:5]}</text>')
    # walls
    for w in layout['walls']:
        t = w['thickness']
        if t > 0:
            b = wall_band(w)
            if b.geom_type == 'Polygon':
                svg.append(f'<polygon points="{pts(b.exterior.coords)}" fill="#222"/>')
            else:
                for g in b.geoms:
                    svg.append(f'<polygon points="{pts(g.exterior.coords)}" fill="#222"/>')
        else:
            p = LineString(w['path'])
            svg.append(f'<polyline points="{pts(p.coords)}" fill="none" stroke="#222" stroke-width="1" stroke-dasharray="4,3"/>')
    # doors
    for d in layout['doors']:
        seg = door_segment(layout, d)
        if seg is not None:
            svg.append(f'<polygon points="{pts(seg.exterior.coords)}" fill="#2ecc40" stroke="#145a1e" stroke-width="0.7"/>')
    # labels
    for lab, s in ls:
        if s is None:
            x, y = T(*lab['at'])
            svg.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="11" fill="red" text-anchor="middle">MISSING {lab["type"]}</text>')
            continue
        c = s.representative_point()
        x, y = T(c.x, c.y)
        u = lab.get('unit')
        txt = f'{lab["type"]}' + (f' u{u}' if u is not None else ' pub')
        svg.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="10" text-anchor="middle" fill="#222">{txt}</text>')
        if show_areas:
            svg.append(f'<text x="{x:.0f}" y="{y+11:.0f}" font-size="9" text-anchor="middle" fill="#444">{s.area:.1f} m2</text>')
    # grid
    for gx in range(0, 56, 5):
        x1, y1 = T(gx, 0); x2, y2 = T(gx, 31)
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#ddd" stroke-width="0.5"/>')
        svg.append(f'<text x="{x1+2}" y="{H-2}" font-size="8" fill="#999">{gx}</text>')
    for gy in range(0, 31, 5):
        x1, y1 = T(0, gy); x2, y2 = T(56, gy)
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#ddd" stroke-width="0.5"/>')
        svg.append(f'<text x="2" y="{y1-2}" font-size="8" fill="#999">{gy}</text>')
    svg.append('</svg>')
    open(path, 'w').write('\n'.join(svg))

if __name__ == '__main__':
    import sys
    print('plate', OUTLINE.area)
    print('inner@0.3', OUTLINE.buffer(-0.3, join_style=2).area)
    for ct, cg in CORES:
        print(ct, round(cg.area, 2), cg.bounds)
