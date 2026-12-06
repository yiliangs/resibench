import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout_test.json'))
outline=Polygon(data['outline'])
minx,miny,maxx,maxy=outline.bounds
W=1400; sc=W/(maxx-minx+2); H=int((maxy-miny+2)*sc)
def X(x): return (x-minx+1)*sc
def Y(y): return H-(y-miny+1)*sc
colors={0:'#f4a261',1:'#e76f51',2:'#2a9d8f',3:'#457b9d',4:'#8ab17d',None:'#cccccc'}
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:#fff">']
# facade band
fac=lay['facade']
band=outline.difference(outline.buffer(-fac,join_style=2))
def poly_svg(p,fill,stroke='none',sw=0,op=1):
    if p.geom_type=='Polygon': gs=[p]
    else: gs=list(p.geoms)
    for g in gs:
        pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in g.exterior.coords)
        svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
poly_svg(band,'#999')
# rooms (from labels: reconstruct approx by drawing label markers + unit zones not available; draw walls/cores/doors)
for c in data['cores']:
    poly_svg(Polygon(c['polygon']),'#555')
for w in lay['walls']:
    pts=w['path']; t=w['thickness']
    if t>0:
        ls=LineString(pts).buffer(t/2,cap_style=2)
        poly_svg(ls,'#222')
    else:
        d='M '+' L '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in pts)
        svg.append(f'<path d="{d}" stroke="#222" stroke-width="1" fill="none"/>')
for d in lay['doors']:
    x,y=d['at']; col='#c1121f' if d['kind']=='entrance' else '#1d3557'
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{d["width"]*sc/2:.1f}" fill="none" stroke="{col}" stroke-width="2"/>')
for l in lay['labels']:
    x,y=l['at']; u=l.get('unit')
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{colors[u]}"/>')
    svg.append(f'<text x="{X(x)+4:.1f}" y="{Y(y)-4:.1f}" font-size="11" font-family="sans-serif">{l["type"][:4]}{"" if u is None else u}</text>')
svg.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(svg))
print('svg written', W, H)
