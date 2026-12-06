import gen
from shapely.geometry import LineString
from geom import to_xy

net, polys, assigned, obs = gen.check()
SC = 22
def T(p):
    x, y = to_xy(p)
    return (x*SC, -y*SC)
# bounds in xy
xs = []; ys = []
for p in gen.outline.exterior.coords:
    x, y = to_xy(p); xs.append(x); ys.append(y)
minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
W = (maxx-minx)*SC+40; H = (maxy-miny)*SC+40
def pt(p):
    x, y = to_xy(p)
    return f'{(x-minx)*SC+20:.1f},{(maxy-y)*SC+20:.1f}'
def poly_svg(poly, fill, stroke='none', sw=0, op=1):
    rings = [poly.exterior]+list(poly.interiors)
    d = ''
    for r in rings:
        d += 'M'+' L'.join(pt(c) for c in r.coords)+' Z '
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" fill-opacity="{op}" fill-rule="evenodd"/>'

UCOL = ['#f4a261','#e76f51','#2a9d8f','#264653','#e9c46a','#8ab17d']
TCOL = {'living':'#ffe8a3','bedroom':'#cfe8ff','kitchen':'#ffd6e0','bathroom':'#d0f0f0','corridor':'#eeeeee','storeroom':'#e0d0ff','balcony':'#d8f5d0'}
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}">',
         f'<rect width="{W:.0f}" height="{H:.0f}" fill="white"/>']
parts.append(poly_svg(gen.outline, '#ffffff', '#000', 2))
for i, poly in enumerate(polys):
    a = assigned[i]
    fill = TCOL.get(a[0], '#fff') if a else '#fdd'
    parts.append(poly_svg(poly, fill, '#999', 0.5))
for path, t in gen.walls:
    if t > 0:
        b = LineString(path).buffer(t/2, cap_style=2, join_style=2)
        parts.append(poly_svg(b, '#333'))
for c in gen.cores:
    parts.append(poly_svg(c, '#bbb', '#000', 1))
for (p, w, k) in gen.doors:
    x, y = to_xy(p)
    col = '#0a0' if k == 'entrance' else '#06c'
    parts.append(f'<circle cx="{(x-minx)*SC+20:.1f}" cy="{(maxy-y)*SC+20:.1f}" r="3" fill="{col}"/>')
for (p, typ, un) in gen.labels:
    x, y = to_xy(p)
    parts.append(f'<text x="{(x-minx)*SC+20:.1f}" y="{(maxy-y)*SC+20:.1f}" font-size="7" text-anchor="middle">{typ[:3]}{un if un is not None else ""}</text>')
parts.append('</svg>')
open('/home/agent/work/render.svg', 'w').write('\n'.join(parts))
print('wrote render.svg', W, H)
