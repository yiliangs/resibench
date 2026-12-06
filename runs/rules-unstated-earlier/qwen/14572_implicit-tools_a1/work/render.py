import json
from shapely.geometry import Point
from geom import OUTLINE, CORES, wall_band, faces
from shapely.ops import unary_union

lay = json.load(open('layout.json'))
inner, polys = faces(lay)
SC = 34
Wd, Hd = 26.5 * SC, 23.2 * SC
def X(x): return round(x * SC, 1)
def Y(y): return round(Hd - y * SC, 1)
def path(g):
    out = []
    rings = [g.exterior] + list(g.interiors) if g.geom_type == 'Polygon' else [p.exterior for p in g.geoms]
    for r in rings:
        out.append('M ' + ' L '.join(f'{X(x)} {Y(y)}' for x, y in r.coords) + ' Z')
    return ' '.join(out)

cols = {0: '#cfe3f7', 1: '#d8efd3', 2: '#fbe6c8', 3: '#f3d6e4', 4: '#e2dcf5', None: '#eeeeee'}
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}">',
   f'<rect width="{Wd}" height="{Hd}" fill="white"/>']
s.append(f'<path d="{path(OUTLINE)}" fill="#f7f7f7" stroke="#333" stroke-width="1"/>')
s.append(f'<path d="{path(OUTLINE.difference(inner))}" fill="#9a9a9a"/>')
for f in polys:
    hits = [l for l in lay['labels'] if f.contains(Point(l['at']))]
    u = hits[0].get('unit') if len(hits) == 1 else None
    s.append(f'<path d="{path(f)}" fill="{cols[u]}" stroke="#bbb" stroke-width="0.4"/>')
for c in CORES:
    s.append(f'<path d="{path(c)}" fill="#555"/>')
for w in lay['walls']:
    if w['thickness'] > 0:
        s.append(f'<path d="{path(wall_band(w))}" fill="#222"/>')
    else:
        p = w['path']
        s.append('<polyline points="' + ' '.join(f'{X(x)},{Y(y)}' for x, y in p) + '" fill="none" stroke="#4a90d9" stroke-width="1.5" stroke-dasharray="4 3"/>')
for d in lay['doors']:
    x, y = d['at']
    s.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{d["width"]*SC/2}" fill="none" stroke="{"#c0392b" if d["kind"]=="entrance" else "#27ae60"}" stroke-width="2"/>')
for f in polys:
    hits = [l for l in lay['labels'] if f.contains(Point(l['at']))]
    if len(hits) != 1:
        continue
    l = hits[0]
    c = f.representative_point()
    txt = f"{l['type'][:4]}{'' if l.get('unit') is None else l['unit']} {f.area:.1f}"
    s.append(f'<text x="{X(c.x)}" y="{Y(c.y)}" font-size="11" font-family="sans-serif" text-anchor="middle" fill="#111">{txt}</text>')
s.append('</svg>')
open('plan.svg', 'w').write('\n'.join(s))
print('ok')
