import json, math
from shapely.geometry import Point, LineString
from shapely.ops import unary_union, split
import build as B
params=json.load(open('/home/agent/work/params.json'))
walls,labels,doors=B.generate(params)
interior=B.OUT.buffer(-B.FAC)
wb=[];zero=[]
for pts,t in walls:
    wp=[B.W(p) for p in pts]
    if t>0: wb.append(LineString(wp).buffer(t/2,cap_style=2))
    else: zero.append(LineString(wp))
free=interior.difference(unary_union(wb)).difference(unary_union([c['poly'] for c in B.CORES]))
for zl in zero:
    nxt=[]
    for poly in B.polys(free):
        try: nxt.extend(B.polys(split(poly,zl)))
        except Exception: nxt.append(poly)
    free=unary_union(nxt)
cells=B.polys(free)
rows=[]
for p,t,u in labels:
    wp=B.W(p)
    for c in cells:
        if c.contains(Point(wp)):
            rows.append((u if u is not None else -1,t,round(c.area,2))); break
    else: rows.append((u if u is not None else -1,t,None))
from collections import defaultdict
byu=defaultdict(list)
for u,t,a in rows: byu[u].append((t,a))
for u in sorted(byu):
    print('unit',u, byu[u])
# room type minimums
print('--- min checks ---')
for u,t,a in rows:
    if a is None: print('MISSING CELL',u,t); continue
    if t=='bedroom' and a<10: print('small bedroom',u,a)
    if t=='living' and a<14: print('small living',u,a)
    if t=='bathroom' and a<3.5: print('small bath',u,a)
    if t=='kitchen' and a<5: print('small kitchen',u,a)
# render SVG in local coords
import html
sc=14
xs=[];ys=[]
for p in B.DATA['outline']:
    q=B.L(p);xs.append(q[0]);ys.append(q[1])
Wd=(max(xs)-min(xs))*sc+40; Ht=(max(ys)-min(ys))*sc+40
def X(q): return (q[0]-min(xs))*sc+20
def Y(q): return Ht-((q[1]-min(ys))*sc+20)
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd:.0f}" height="{Ht:.0f}" style="background:#fff">']
def poly(pts,fill,stroke='#333',sw=1):
    s=' '.join(f'{X(q):.1f},{Y(q):.1f}' for q in pts)
    svg.append(f'<polygon points="{s}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
poly([B.L(p) for p in B.DATA['outline']],'#f4f1ea','#222',2)
col={'living':'#cfe3cf','kitchen':'#f3e2b3','bedroom':'#cdd7f0','bathroom':'#e3d3ee','corridor':'#e8e8e8','storeroom':'#ddd','balcony':'#d8ead8'}
for c in cells:
    lab=None
    for p,t,u in labels:
        if c.contains(Point(B.W(p))): lab=(t,u);break
    pts=[B.L(q) for q in c.exterior.coords]
    f=col.get(lab[0],'#fff') if lab else '#fbb'
    poly(pts,f,'#999',0.5)
for c in B.CORES:
    poly([B.L(p) for p in c['poly'].exterior.coords],'#b9b9b9','#444',1)
for p,t,u in labels:
    q=B.L(p); svg.append(f'<text x="{X(q):.1f}" y="{Y(q):.1f}" font-size="8" text-anchor="middle" fill="#222">{t[:4]}{"" if u is None else u}</text>')
for p,w,k in doors:
    q=B.L(p); svg.append(f'<circle cx="{X(q):.1f}" cy="{Y(q):.1f}" r="2.2" fill="{"#c00" if k=="entrance" else "#06c"}"/>')
svg.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(svg))
print('svg written')
