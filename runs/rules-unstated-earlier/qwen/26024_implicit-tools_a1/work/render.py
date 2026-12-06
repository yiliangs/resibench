import json, copy
import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import build as B
from geom import OUT, CORES

P = json.load(open('params.json'))
layout, W, L, D = B.build(copy.deepcopy(P))
info, adj, dr = B.analyse(layout, W, L, D, verbose=False)
FAC = layout['facade']
interior = OUT.buffer(-FAC)

COL = {0: '#f4c7c3', 1: '#c9e4ca', 2: '#c6d8f0', 3: '#f3e2b3', None: '#dddddd'}
S = 26
minx, miny, maxx, maxy = OUT.bounds
Wd = (maxx - minx) * S + 40
Ht = (maxy - miny) * S + 40
def X(x): return (x - minx) * S + 20
def Y(y): return Ht - ((y - miny) * S + 20)
def pts(g): return ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in g)

out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd:.0f}" height="{Ht:.0f}">']
out.append(f'<rect width="{Wd}" height="{Ht}" fill="white"/>')
out.append(f'<polygon points="{pts(OUT.exterior.coords)}" fill="#eeeeee" stroke="#333" stroke-width="2"/>')
for it in info:
    lb = it['label']
    if not lb:
        continue
    f = it['face']
    c = COL[lb[1]]
    out.append(f'<polygon points="{pts(f.exterior.coords)}" fill="{c}" stroke="#888" stroke-width="0.6"/>')
# wall bands
for pts_, th in W:
    if th <= 0:
        continue
    ln = LineString([B.xy(*p) for p in pts_])
    b = ln.buffer(th / 2, cap_style=3, join_style=2)
    out.append(f'<polygon points="{pts(b.exterior.coords)}" fill="#222"/>')
# cores
for c in CORES:
    out.append(f'<polygon points="{pts(c.exterior.coords)}" fill="#999" stroke="#333" stroke-width="1"/>')
    for h in c.interiors:
        out.append(f'<polygon points="{pts(h.coords)}" fill="white" stroke="#333" stroke-width="1"/>')
# doors
for (s, t), wd, k in D:
    p = B.xy(s, t)
    col = '#c00' if k == 'entrance' else '#06c'
    out.append(f'<circle cx="{X(p[0]):.1f}" cy="{Y(p[1]):.1f}" r="3.2" fill="{col}"/>')
# labels
for it in info:
    lb = it['label']
    if not lb:
        continue
    c = it['face'].representative_point()
    txt = lb[0][:4] + (f' u{lb[1]}' if lb[1] is not None else ' pub')
    out.append(f'<text x="{X(c.x):.1f}" y="{Y(c.y):.1f}" font-size="9" text-anchor="middle" fill="#222">{txt} {it["area"]:.1f}</text>')
out.append('</svg>')
open('layout.svg', 'w').write('\n'.join(out))
print('wrote layout.svg', Wd, Ht)
