import json
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
FAC=lay['facade']
outline=Polygon(data['outline'])
interior=outline.buffer(-FAC, join_style=2)
cores=[]
for c in data['cores']:
    pg=c['polygon']
    cores.append(Polygon(pg['exterior'],pg['holes']) if isinstance(pg,dict) else Polygon(pg))
core_union=unary_union(cores)
wg=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in lay['walls'] if w['thickness']>0]
free=interior.difference(core_union).difference(unary_union(wg))
spaces=[g for g in (free.geoms if isinstance(free,MultiPolygon) else [free]) if g.area>0.05]
assign={}
for lab in lay['labels']:
    pt=Point(lab['at'])
    for i,sp in enumerate(spaces):
        if sp.contains(pt): assign[i]=lab
minx,miny,maxx,maxy=outline.bounds
S=28; PAD=20
W=int((maxx-minx)*S+2*PAD); H=int((maxy-miny)*S+2*PAD)
def X(x): return PAD+(x-minx)*S
def Y(y): return H-PAD-(y-miny)*S
def ring(coords): return ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in coords)
col={0:'#cfe3ff',1:'#d6f5d6',2:'#ffe6cc','pub':'#eeeeee',None:'#f7f7f7'}
out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">']
out.append(f'<rect width="{W}" height="{H}" fill="white"/>')
out.append(f'<polygon points="{ring(outline.exterior.coords)}" fill="#fff" stroke="#333" stroke-width="2"/>')
for i,sp in enumerate(spaces):
    a=assign.get(i); u=a.get('unit','pub') if a else None
    c=col.get(u,'#f7f7f7')
    out.append(f'<polygon points="{ring(sp.exterior.coords)}" fill="{c}" stroke="#999" stroke-width="0.5"/>')
for c in cores:
    out.append(f'<polygon points="{ring(c.exterior.coords)}" fill="#888" stroke="#444" stroke-width="1"/>')
for w in lay['walls']:
    p=w['path']; t=w['thickness']
    pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in p)
    out.append(f'<polyline points="{pts}" fill="none" stroke="#222" stroke-width="{max(t*S,1):.1f}" stroke-linecap="butt"/>')
for d in lay['doors']:
    x,y=d['at']; out.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{"red" if d["kind"]=="entrance" else "#0a0"}"/>')
for i,sp in enumerate(spaces):
    a=assign.get(i)
    if not a: continue
    cx,cy=sp.centroid.x,sp.centroid.y
    txt=a['type'][:4]+(f' {a["unit"]}' if 'unit' in a else '')
    out.append(f'<text x="{X(cx):.1f}" y="{Y(cy):.1f}" font-size="9" text-anchor="middle" fill="#222">{txt}</text>')
out.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(out))
print('wrote plan.svg',W,H)
