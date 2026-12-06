import check as C, design as D
from frame import OUT_L, CORES_L
from shapely.ops import unary_union

walls, faces, solid, labels, net, used = C.analyse(verbose=False)
S = 22
minx, miny, maxx, maxy = OUT_L.bounds
W, H = (maxx-minx+2)*S, (maxy-miny+2)*S
def X(x): return (x-minx+1)*S
def Y(y): return H-(y-miny+1)*S
COL = {'living':'#ffd9a0','kitchen':'#ffe9b0','dining':'#ffe2c0','bedroom':'#cfe4ff',
       'bathroom':'#c9efe6','corridor':'#e8e8e8','storeroom':'#e0d6c8','balcony':'#d8f0c0'}
UC = ['#c0392b','#2980b9','#27ae60','#8e44ad']
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}">',
       f'<rect width="{W:.0f}" height="{H:.0f}" fill="white"/>']
def poly(p, fill, stroke='none', sw=0, op=1.0):
    pts = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in p.exterior.coords)
    out.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
poly(OUT_L, '#f7f7f7', '#333', 1)
for l in labels:
    poly(l['face'], COL[l['typ']], '#999', 0.5)
for t, p in CORES_L:
    poly(p, '#555')
for o, c, u, v, t in walls:
    if t == 0: continue
    b = C.band(o, c, u, v, t)
    poly(b, '#222')
for o, c, s, w, kind in D.DOORS:
    if o == 'h':
        x0, y0, x1, y1 = s-w/2, c, s+w/2, c
    else:
        x0, y0, x1, y1 = c, s-w/2, c, s+w/2
    col = '#e74c3c' if kind == 'entrance' else '#f39c12'
    out.append(f'<line x1="{X(x0):.1f}" y1="{Y(y0):.1f}" x2="{X(x1):.1f}" y2="{Y(y1):.1f}" stroke="{col}" stroke-width="4"/>')
for l in labels:
    x, y = l['at']
    txt = l['typ'][:4] + ('' if l['unit'] is None else str(l['unit']))
    out.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="11" font-family="sans-serif" text-anchor="middle" fill="#222">{txt}</text>')
    out.append(f'<text x="{X(x):.1f}" y="{Y(y)+11:.1f}" font-size="9" font-family="sans-serif" text-anchor="middle" fill="#555">{l["face"].area:.1f}</text>')
out.append('</svg>')
open('/home/agent/work/plan.svg', 'w').write('\n'.join(out))
print('written', W, H)
