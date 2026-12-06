import json
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union
from geom import OUTLINE, CORES, CORE_UNION, usable, DATA

def svg_poly(p, fill, stroke='none', sw=0.0, opacity=1.0):
    def ring(coords):
        return 'M ' + ' L '.join(f'{x:.3f},{y:.3f}' for x, y in coords) + ' Z'
    if isinstance(p, MultiPolygon):
        d = ' '.join(ring(g.exterior.coords) + ' ' + ' '.join(ring(h.coords) for h in g.interiors) for g in p.geoms)
    else:
        d = ring(p.exterior.coords) + ' ' + ' '.join(ring(h.coords) for h in p.interiors)
    return f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"/>'

def svg_line(l, stroke, sw):
    pts = ' '.join(f'{x:.3f},{y:.3f}' for x, y in l.coords)
    return f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>'

def render(walls=None, labels=None, doors=None, fname='/home/agent/work/view.svg', facade=0.3):
    minx, miny, maxx, maxy = OUTLINE.bounds
    W = maxx - minx + 2
    H = maxy - miny + 2
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{minx-1} {-(maxy+1)} {W} {H}" width="{W*22}" height="{H*22}">',
         f'<g transform="scale(1,-1)">']
    s.append(svg_poly(OUTLINE, '#f5f0e6'))
    s.append(svg_poly(usable(facade), '#ffffff'))
    for c in CORES:
        s.append(svg_poly(c, '#b9b9b9'))
    if walls:
        for w in walls:
            t = w['thickness']
            if t > 0:
                buf = LineString(w['path']).buffer(t/2, cap_style=2, join_style=2)
                s.append(svg_poly(buf, '#333333'))
            else:
                s.append(svg_line(LineString(w['path']), '#00aa00', 0.03))
    if doors:
        for d in doors:
            x, y = d['at']
            s.append(f'<circle cx="{x}" cy="{y}" r="{d["width"]/2}" fill="none" stroke="{"#cc0000" if d["kind"]=="entrance" else "#0066cc"}" stroke-width="0.06"/>')
    if labels:
        for lb in labels:
            x, y = lb['at']
            t = lb['type']
            u = lb.get('unit', '')
            s.append(f'<circle cx="{x}" cy="{y}" r="0.12" fill="#ff8800"/>')
            s.append(f'<text x="0.15" y="0.2" font-size="0.6" fill="#000" transform="translate({x},{y}) scale(1,-1)">{t[:4]}{u}</text>')
    s.append('</g></svg>')
    open(fname, 'w').write('\n'.join(s))

if __name__ == '__main__':
    render()
    print('wrote view.svg')
