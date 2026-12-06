import json, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('input.json'))
outline = Polygon(data['outline'])

S = 22  # px per metre
W = int(43*S); H = int(40*S)
def tx(p): return (p[0]*S, H - p[1]*S)

def poly_path(poly):
    parts = []
    rings = [poly.exterior] + list(poly.interiors)
    for r in rings:
        pts = [tx(c) for c in r.coords]
        parts.append('M ' + ' L '.join(f'{x:.1f},{y:.1f}' for x,y in pts) + ' Z')
    return ' '.join(parts)

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
svg.append(f'<rect width="{W}" height="{H}" fill="white"/>')
# grid
for gx in range(0,44,2):
    svg.append(f'<line x1="{gx*S}" y1="0" x2="{gx*S}" y2="{H}" stroke="#eee" stroke-width="1"/>')
    svg.append(f'<text x="{gx*S+2}" y="{H-2}" font-size="10" fill="#888">{gx}</text>')
for gy in range(0,40,2):
    svg.append(f'<line x1="0" y1="{H-gy*S}" x2="{W}" y2="{H-gy*S}" stroke="#eee" stroke-width="1"/>')
    svg.append(f'<text x="2" y="{H-gy*S-2}" font-size="10" fill="#888">{gy}</text>')
svg.append(f'<path d="{poly_path(outline)}" fill="#f5f5dc" stroke="black" stroke-width="2"/>')
for c in data['cores']:
    p = Polygon(c['polygon'])
    col = {'staircase':'#c66','elevator':'#69c','shaft':'#999'}[c['type']]
    svg.append(f'<path d="{poly_path(p)}" fill="{col}" stroke="black" stroke-width="1"/>')

if len(sys.argv) > 1:
    lay = json.load(open(sys.argv[1]))
    fac = lay['facade']
    inner = outline.buffer(-fac, join_style=2)
    svg.append(f'<path d="{poly_path(inner)}" fill="none" stroke="#0a0" stroke-width="1" stroke-dasharray="4,3"/>')
    for w in lay['walls']:
        ls = LineString(w['path'])
        t = w['thickness']
        if t > 0:
            band = ls.buffer(t/2, cap_style=2, join_style=2)
            svg.append(f'<path d="{poly_path(band)}" fill="#333" stroke="none"/>')
        else:
            pts=[tx(c) for c in w['path']]
            svg.append('<polyline points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'" fill="none" stroke="#0a0" stroke-width="1.5" stroke-dasharray="5,3"/>')
    for d in lay.get('doors',[]):
        x,y = tx(d['at'])
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="none" stroke="{"red" if d["kind"]=="entrance" else "blue"}" stroke-width="2"/>')
    colors = ['#e6b8ff','#b8e6ff','#ffe6b8','#b8ffcc']
    for lb in lay['labels']:
        x,y = tx(lb['at'])
        u = lb.get('unit')
        col = colors[u] if u is not None else '#ddd'
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{col}" stroke="black"/>')
        svg.append(f'<text x="{x+6:.1f}" y="{y+4:.1f}" font-size="11" fill="black">{lb["type"][:4]}{u if u is not None else ""}</text>')
svg.append('</svg>')
open('plot.svg','w').write('\n'.join(svg))
print('wrote plot.svg')
