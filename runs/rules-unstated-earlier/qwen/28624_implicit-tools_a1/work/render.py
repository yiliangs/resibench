import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
J = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]
F = J['facade']
interior = OUT.buffer(-F, join_style=2)
bands = [LineString(w['path']).buffer((w['thickness'] if w['thickness'] > 0 else 1e-4) / 2, cap_style=2, join_style=2) for w in J['walls']]
free = interior.difference(unary_union(bands + CORES))
parts = [g for g in getattr(free, 'geoms', [free]) if g.geom_type == 'Polygon' and g.area > 0.02]

S = 34
minx, miny, maxx, maxy = OUT.bounds
Wd = int((maxx - minx) * S) + 40; Ht = int((maxy - miny) * S) + 40
def X(x): return (x - minx) * S + 20
def Y(y): return Ht - ((y - miny) * S + 20)
def pts(g): return ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in g.exterior.coords)

col = {0: '#cfe3ff', 1: '#ffe6cc', None: '#dddddd'}
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Ht}"><rect width="{Wd}" height="{Ht}" fill="white"/>']
svg.append(f'<polygon points="{pts(OUT)}" fill="#f4f4f4" stroke="#333" stroke-width="2"/>')
fb = OUT.difference(interior)
for g in getattr(fb, 'geoms', [fb]):
    if g.geom_type == 'Polygon': svg.append(f'<polygon points="{pts(g)}" fill="#999"/>')
for r in parts:
    lb = None
    for Lb in J['labels']:
        if r.contains(Point(Lb['at'])): lb = Lb; break
    u = lb.get('unit') if lb else None
    c = col.get(u, '#eee')
    if lb and lb['type'] == 'balcony': c = '#d8f5d0'
    svg.append(f'<polygon points="{pts(r)}" fill="{c}" stroke="#bbb" stroke-width="0.5"/>')
for c in CORES:
    svg.append(f'<polygon points="{pts(c)}" fill="#666"/>')
for w in J['walls']:
    if w['thickness'] > 0:
        b = LineString(w['path']).buffer(w['thickness'] / 2, cap_style=2, join_style=2)
        for g in getattr(b, 'geoms', [b]):
            if g.geom_type == 'Polygon': svg.append(f'<polygon points="{pts(g)}" fill="#222"/>')
    else:
        p = w['path']; svg.append(f'<polyline points="{X(p[0][0]):.1f},{Y(p[0][1]):.1f} {X(p[-1][0]):.1f},{Y(p[-1][1]):.1f}" stroke="#222" stroke-width="1" stroke-dasharray="4,3"/>')
for dr in J['doors']:
    x, y = dr['at']; svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4" fill="{"red" if dr["kind"]=="entrance" else "#0a0"}"/>')
for Lb in J['labels']:
    x, y = Lb['at']; t = Lb['type']; u = Lb.get('unit', '')
    svg.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="11" font-family="sans-serif" text-anchor="middle" fill="#000">{t[:4]}{u}</text>')
svg.append('</svg>')
open('/home/agent/work/layout.svg', 'w').write('\n'.join(svg))
print('wrote layout.svg', Wd, Ht)
