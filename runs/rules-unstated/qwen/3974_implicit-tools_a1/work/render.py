import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
data=json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
out=json.load(open('/home/agent/work/layout.json'))
theta=math.atan2(1.39,11.92);c,s=math.cos(theta),math.sin(theta)
def tl(p):
    x,y=p[0]-6.32,p[1];return(x*c+y*s,-x*s+y*c)
outline=[tl(p) for p in data['outline']]
cores=[[tl(p) for p in co['polygon']] for co in data['cores']]
walls=[([tl(p) for p in w['path']],w['thickness']) for w in out['walls']]
labels=[(tl(l['at']),l['type'],l.get('unit')) for l in out['labels']]
doors=[(tl(d['at']),d['width'],d['kind']) for d in out['doors']]
# svg bounds
xs=[p[0] for p in outline];ys=[p[1] for p in outline]
minx,maxx=min(xs)-1,max(xs)+1;miny,maxy=min(ys)-1,max(ys)+1
W=700;H=int(W*(maxy-miny)/(maxx-minx))
def X(x):return (x-minx)/(maxx-minx)*W
def Y(y):return H-(y-miny)/(maxy-miny)*H
col={'living':'#f4d35e','kitchen':'#ee964b','bedroom':'#a8dadc','bathroom':'#457b9d','corridor':'#e0e0e0','storeroom':'#cdb4db','balcony':'#b5e48c',None:'#cccccc'}
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:white">']
def poly(pts,fill,stroke='none',sw=0,op=1):
    p=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in pts)
    svg.append(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
poly(outline,'#ffffff','#333',2)
# facade band
loc=Polygon(outline);inter=loc.buffer(-out['facade'])
fb=loc.difference(inter)
for g in (fb.geoms if hasattr(fb,'geoms') else [fb]):
    poly(list(g.exterior.coords),'#888888')
# rooms
wu=unary_union([LineString(p).buffer(t/2,cap_style=2,join_style=2) if t>0 else LineString(p) for p,t in walls])
cu=unary_union([Polygon(p) for p in cores])
free=inter.difference(wu).difference(cu)
for g in free.geoms:
    pt=g.representative_point()
    typ=None;unit=None
    for (lx,ly),t,u in labels:
        if g.contains(Point(lx,ly)):typ=t;unit=u;break
    fill=col.get(typ,'#ff0000') if typ else '#f8f8f8'
    poly(list(g.exterior.coords),fill,'#999',0.5)
# cores
for p in cores: poly(p,'#555555')
# walls
for p,t in walls:
    if t>0:
        svg.append(f'<polyline points="{" ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in p)}" fill="none" stroke="#222" stroke-width="{max(1,t/(maxx-minx)*W):.1f}"/>')
# doors
for (x,y),w,k in doors:
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{"red" if k=="entrance" else "green"}"/>')
# labels
for (x,y),t,u in labels:
    svg.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="9" text-anchor="middle" fill="#000">{t[:4]}{"" if u is None else u}</text>')
svg.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(svg))
print("wrote plan.svg",W,H)
