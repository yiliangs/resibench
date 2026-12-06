import json
from check import components, OUTLINE, CORES, wall_band

layout = json.load(open('/home/agent/work/layout.json'))
polys, inner = components(layout)
labels = layout['labels']
from shapely.geometry import Point
colors = {0:'#f4a9a8',1:'#a8c8f4',2:'#a9f4b0',3:'#f4e3a8',None:'#cccccc'}
tcol = {'balcony':'#e8e8d0'}
S = 14
W = int(17.5*S); H = int(41.5*S)
def X(x): return x*S
def Y(y): return H - y*S
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
out.append(f'<rect width="{W}" height="{H}" fill="white"/>')
def path_of(g):
    d = ''
    for ring in [g.exterior]+list(g.interiors):
        pts = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in ring.coords)
        d += f'M{pts}Z '
    return d
# outline
out.append(f'<path d="{path_of(OUTLINE)}" fill="#f7f7f7" stroke="#333" stroke-width="2"/>')
for j,p in enumerate(polys):
    lab = None
    for l in labels:
        if p.covers(Point(l['at'])):
            lab = l; break
    u = lab.get('unit') if lab else None
    c = tcol.get(lab['type']) if lab and lab['type'] in tcol else colors.get(u,'#ff00ff')
    out.append(f'<path d="{path_of(p)}" fill="{c}" stroke="#666" stroke-width="0.5"/>')
    cx, cy = p.representative_point().coords[0]
    txt = f"{lab['type'][:4]}{'' if u is None else u} {p.area:.1f}" if lab else f"?? {p.area:.1f}"
    out.append(f'<text x="{X(cx):.1f}" y="{Y(cy):.1f}" font-size="7" text-anchor="middle" fill="#222">{txt}</text>')
for c in CORES:
    out.append(f'<path d="{path_of(c)}" fill="#888" stroke="#444" stroke-width="1"/>')
for w in layout['walls']:
    b = wall_band(w)
    if b.is_empty: continue
    gs = list(b.geoms) if b.geom_type=='MultiPolygon' else [b]
    for g in gs:
        out.append(f'<path d="{path_of(g)}" fill="#222"/>')
for d in layout['doors']:
    x,y = d['at']
    out.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{"red" if d["kind"]=="entrance" else "#0a0"}"/>')
out.append('</svg>')
open('/home/agent/work/preview.svg','w').write('\n'.join(out))
print('svg written')
