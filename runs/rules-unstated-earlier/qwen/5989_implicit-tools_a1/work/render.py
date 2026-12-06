import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
M = json.load(open('/home/agent/work/model.json'))
ANG = math.radians(39.5); C,S = math.cos(ANG), math.sin(ANG)
def to_uv(x,y): return (x*C+y*S, -x*S+y*C)
outline = Polygon(D['outline'])
interior = outline.buffer(-0.3, join_style=2)
cores = []
for c in D['cores']:
    pg=c['polygon']; poly = Polygon(pg['exterior']) if isinstance(pg,dict) else Polygon(pg)
    cores.append(poly)
bands=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in M['walls'] if t>0]
free = interior.difference(unary_union(bands+cores))
zero=[LineString(p) for p,t in M['walls'] if t==0]
def cells_of(poly):
    ml=unary_union([poly.exterior]+list(poly.interiors)+zero)
    return [g for g in polygonize(ml) if poly.contains(g.representative_point())]
polys=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
cells=[]
for p in polys: cells+=cells_of(p)
assign=[]
for pt,ty,un in M['labels']:
    P=Point(pt); hit=[i for i,c in enumerate(cells) if c.contains(P)]
    assign.append(hit[0] if hit else None)

# render in uv frame
import html
SCALE=14
def uv_pts(coords): return [to_uv(x,y) for x,y in coords]
alluv = uv_pts(outline.exterior.coords)
minu=min(p[0] for p in alluv)-1; maxu=max(p[0] for p in alluv)+1
minv=min(p[1] for p in alluv)-1; maxv=max(p[1] for p in alluv)+1
Wd=(maxu-minu)*SCALE; Ht=(maxv-minv)*SCALE
def X(u): return (u-minu)*SCALE
def Y(v): return Ht-(v-minv)*SCALE
COL={'living':'#ffd9a0','kitchen':'#ffe9b0','dining':'#ffe2c0','bedroom':'#cfe3ff','bathroom':'#c9f0e4','corridor':'#e8e8e8','storeroom':'#e0d4f0','balcony':'#d8f5c8'}
out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd:.0f}" height="{Ht:.0f}" viewBox="0 0 {Wd:.0f} {Ht:.0f}">']
out.append(f'<rect width="{Wd:.0f}" height="{Ht:.0f}" fill="white"/>')
# outline
pts=' '.join(f'{X(u):.1f},{Y(v):.1f}' for u,v in alluv)
out.append(f'<polygon points="{pts}" fill="#f7f7f7" stroke="#333" stroke-width="2"/>')
# cells colored by label
for i,c in enumerate(cells):
    lab=[j for j,a in enumerate(assign) if a==i]
    fill='#ffffff'
    if lab:
        ty=M['labels'][lab[0]][1]; fill=COL.get(ty,'#ddd')
    for ring in [c.exterior]+list(c.interiors):
        pp=' '.join(f'{X(u):.1f},{Y(v):.1f}' for u,v in uv_pts(ring.coords))
        out.append(f'<polygon points="{pp}" fill="{fill}" stroke="#999" stroke-width="0.5"/>')
# cores
for cp in cores:
    pp=' '.join(f'{X(u):.1f},{Y(v):.1f}' for u,v in uv_pts(cp.exterior.coords))
    out.append(f'<polygon points="{pp}" fill="#888" stroke="#444" stroke-width="1"/>')
# walls
for p,t in M['walls']:
    pp=' '.join(f'{X(u):.1f},{Y(v):.1f}' for u,v in uv_pts(p))
    w=max(t*SCALE,0.6)
    out.append(f'<polyline points="{pp}" fill="none" stroke="#222" stroke-width="{w:.1f}"/>')
# doors
for pt,w,k in M['doors']:
    u,v=to_uv(*pt); col='#c00' if k=='entrance' else '#06c'
    out.append(f'<circle cx="{X(u):.1f}" cy="{Y(v):.1f}" r="{max(w*SCALE/2,2):.1f}" fill="{col}" opacity="0.7"/>')
# labels
for (pt,ty,un),a in zip(M['labels'],assign):
    u,v=to_uv(*pt)
    txt=f'{ty[:4]}{un if un is not None else ""}'
    if a is None: txt+='!!'
    out.append(f'<text x="{X(u):.1f}" y="{Y(v):.1f}" font-size="9" text-anchor="middle" fill="#000">{html.escape(txt)}</text>')
out.append('</svg>')
open('/home/agent/work/layout.svg','w').write('\n'.join(out))
print('svg written', Wd, Ht, 'cells', len(cells))
