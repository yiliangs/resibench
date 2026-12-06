import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from build import OUT, CORES

js = json.load(open('/home/agent/work/layout.json'))
S = 34.0
W = int(28*S); H = int(24*S)
def pts(coords):
    return ' '.join(f'{x*S:.1f},{H-y*S:.1f}' for x, y in coords)
def geom(g, fill, extra=''):
    out = []
    polys = list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
    for p in polys:
        if p.is_empty or p.area < 1e-9: continue
        d = 'M ' + pts(p.exterior.coords) + ' Z'
        for r in p.interiors:
            d += ' M ' + pts(r.coords) + ' Z'
        out.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" {extra}/>')
    return '\n'.join(out)

poly = Polygon(OUT)
F = js['facade']
inner = poly.buffer(-F)
bands = unary_union([LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
                     for w in js['walls'] if w['thickness'] > 0])
cores = unary_union([Polygon(c[1]) for c in CORES])
free = poly.difference(unary_union([poly.difference(inner), bands, cores]))
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="white"/>']
svg.append(geom(poly, '#dddddd'))
svg.append(geom(inner, '#ffffff'))
svg.append(geom(free, '#f2f7ff'))
svg.append(geom(bands, '#333333'))
svg.append(geom(cores, '#888888'))
svg.append(geom(poly.boundary.buffer(0.02), '#000000'))
col = {0: '#1a6fb0', 1: '#b04a1a'}
for lab in js['labels']:
    x, y = lab['at']
    c = col.get(lab.get('unit'), '#006600')
    svg.append(f'<circle cx="{x*S:.1f}" cy="{H-y*S:.1f}" r="3" fill="{c}"/>')
    svg.append(f'<text x="{x*S+5:.1f}" y="{H-y*S:.1f}" font-size="13" fill="{c}">{lab["type"]}{lab.get("unit","")}</text>')
for d in js['doors']:
    x, y = d['at']
    svg.append(f'<circle cx="{x*S:.1f}" cy="{H-y*S:.1f}" r="5" fill="none" stroke="#cc0000" stroke-width="2"/>')
svg.append('</svg>')
open('/home/agent/work/plan.svg', 'w').write('\n'.join(svg))
print('ok')
