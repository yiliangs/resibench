import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

INP = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(INP['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in INP['cores']]

def wall_band(w):
    t = w['thickness']
    if t <= 0:
        return None
    ls = LineString(w['path'])
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def facade_band(f):
    return OUTLINE.difference(OUTLINE.buffer(-f, join_style=2))

def spaces(layout):
    f = layout['facade']
    bands = [facade_band(f)] + CORES
    for w in layout['walls']:
        b = wall_band(w)
        if b is not None:
            bands.append(b)
    # zero-thickness walls still split spaces
    free = OUTLINE.difference(unary_union(bands))
    zero = [LineString(w['path']) for w in layout['walls'] if w['thickness'] <= 0]
    if zero:
        from shapely.ops import split, unary_union as uu
        free = free.difference(uu(zero).buffer(1e-7, cap_style=2, join_style=2))
    polys = list(free.geoms) if hasattr(free, 'geoms') else [free]
    return [p for p in polys if p.area > 0.05]

def label_spaces(layout):
    sp = spaces(layout)
    out = []
    used = set()
    for lab in layout['labels']:
        pt = Point(lab['at'])
        found = None
        for i, p in enumerate(sp):
            if p.contains(pt):
                found = i
                break
        if found is None:
            out.append((lab, None, 0.0))
        else:
            if found in used:
                out.append((lab, 'DUP', sp[found].area))
            used.add(found)
            out.append((lab, sp[found], sp[found].area))
    unlabeled = [(i, p) for i, p in enumerate(sp) if i not in used]
    return out, unlabeled

def report(layout):
    out, unlabeled = label_spaces(layout)
    totals = {}
    print('--- spaces ---')
    for lab, p, a in out:
        u = lab.get('unit', '-')
        print(f"{lab['type']:10s} unit={u} area={a:7.2f} {'OK' if p is not None and p != 'DUP' else '*** LABEL PROBLEM ***'}")
        if isinstance(u, int) and lab['type'] != 'balcony':
            totals.setdefault(u, []).append((lab['type'], a))
    print('--- unit totals ---')
    for pr in INP['programme']:
        u = pr['unit_index']
        rooms = totals.get(u, [])
        tot = sum(a for _, a in rooms)
        nrooms = sum(1 for t, _ in rooms if t in ('living', 'bedroom')) + (0.5 if any(t == 'kitchen' for t, _ in rooms) else 0)
        print(f"unit {u}: net={tot:7.2f} target={pr['net_area']:5.1f} diff={tot-pr['net_area']:+6.2f} ({100*(tot-pr['net_area'])/pr['net_area']:+5.1f}%) rooms={nrooms} target={pr['rooms']}")
    if unlabeled:
        print('--- unlabeled spaces ---')
        for i, p in unlabeled:
            c = p.representative_point()
            print(f"area={p.area:7.2f} at ({c.x:.2f},{c.y:.2f})")

def svg(layout, path, show_unlabeled=True):
    W, H = 1000, 1180
    minx, miny, maxx, maxy = OUTLINE.bounds
    pad = 1.0
    sc = min(W/(maxx-minx+2*pad), H/(maxy-miny+2*pad))
    def tx(x, y):
        return (pad + x - minx)*sc, H - (pad + y - miny)*sc
    def pstr(coords):
        return ' '.join(f'{tx(x,y)[0]:.1f},{tx(x,y)[1]:.1f}' for x, y in coords)
    def poly_svg(p, fill, stroke='none', sw=0, op=1.0):
        s = ''
        geoms = p.geoms if hasattr(p, 'geoms') else [p]
        for g in geoms:
            if g.is_empty: continue
            ext = pstr(g.exterior.coords)
            holes = ''.join(f' M {pstr(h.coords)} Z' for h in g.interiors)
            d = f'M {ext} Z' + holes
            s += f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>'
        return s
    els = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="white"/>']
    els.append(poly_svg(OUTLINE, '#f5f0e8', '#333', 1))
    els.append(poly_svg(facade_band(layout['facade']), '#8a8a8a'))
    for c in CORES:
        els.append(poly_svg(c, '#b0b0b0', '#555', 1))
    sp = spaces(layout)
    out, unlabeled = label_spaces(layout)
    colors = {'living':'#ffe9a8','kitchen':'#ffc4c4','dining':'#ffd9a0','bedroom':'#c9e4ff','bathroom':'#c9f2ef','corridor':'#e6e6e6','storeroom':'#ddd0c0','balcony':'#d8f0c8'}
    ucolors = ['#e8b04b','#5b9bd5','#7fc97f','#d67ba8','#9b8bd0','#c9a227']
    labmap = {}
    for lab, p, a in out:
        if p is not None and p != 'DUP':
            fill = colors.get(lab['type'], '#ffffff')
            els.append(poly_svg(p, fill, '#999', 0.5))
    if show_unlabeled:
        for i, p in unlabeled:
            els.append(poly_svg(p, '#f0f0f0', '#bbb', 0.5))
    for w in layout['walls']:
        if w['thickness'] > 0:
            els.append(poly_svg(wall_band(w), '#404040'))
        else:
            pts = pstr(w['path'])
            els.append(f'<polyline points="{pts}" fill="none" stroke="#40a040" stroke-width="1.5" stroke-dasharray="4,3"/>')
    for d in layout.get('doors', []):
        x, y = tx(*d['at'])
        col = '#c00000' if d['kind'] == 'entrance' else '#0060c0'
        els.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{d["width"]*sc/2:.1f}" fill="none" stroke="{col}" stroke-width="2"/>')
    for lab, p, a in out:
        x, y = tx(*lab['at'])
        u = lab.get('unit', '')
        els.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="black"/>')
        els.append(f'<text x="{x+5:.1f}" y="{y-4:.1f}" font-size="13" font-family="sans-serif">{lab["type"][:4]}{u} {a:.1f}</text>')
    if show_unlabeled:
        for i, p in unlabeled:
            c = p.representative_point()
            x, y = tx(c.x, c.y)
            els.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="12" fill="#999" font-family="sans-serif">?{p.area:.1f}</text>')
    # grid every 5 m
    for gx in range(0, int(maxx)+1, 5):
        x1, y1 = tx(gx, miny); x2, y2 = tx(gx, maxy)
        els.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#ddd" stroke-width="0.5"/>')
        els.append(f'<text x="{x1:.1f}" y="{y1+12:.1f}" font-size="10" fill="#888">{gx}</text>')
    for gy in range(0, int(maxy)+1, 5):
        x1, y1 = tx(minx, gy); x2, y2 = tx(maxx, gy)
        els.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#ddd" stroke-width="0.5"/>')
        els.append(f'<text x="{x1+2:.1f}" y="{y1:.1f}" font-size="10" fill="#888">{gy}</text>')
    els.append('</svg>')
    open(path, 'w').write(''.join(els))

if __name__ == '__main__':
    print('plate area', OUTLINE.area)
    for i, c in enumerate(CORES):
        print('core', i, INP['cores'][i]['type'], 'area', round(c.area, 2), 'bounds', tuple(round(v,2) for v in c.bounds))
    print('cores total', sum(c.area for c in CORES))
    print('net target total', sum(p['net_area'] for p in INP['programme']))
    svg({'facade': 0.3, 'walls': [], 'labels': []}, '/home/agent/work/plate.svg')
