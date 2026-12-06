import json
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
data=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(data['outline']); F=L['facade']
inner=OUT.buffer(-F,join_style=2)
cores=[Polygon(c['polygon']) for c in data['cores']]
minx,miny,maxx,maxy=OUT.bounds
S=28; PAD=20
Wd=(maxx-minx)*S+2*PAD; Hd=(maxy-miny)*S+2*PAD
def tx(x,y): return (PAD+(x-minx)*S, Hd-PAD-(y-miny)*S)
def poly(g,fill,stroke='none',sw=0,op=1):
    pts=' '.join(f'{tx(x,y)[0]:.1f},{tx(x,y)[1]:.1f}' for x,y in g.exterior.coords)
    return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>'
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd:.0f}" height="{Hd:.0f}" style="background:#fff">']
s.append(poly(OUT,'#eee','#333',1))
s.append(poly(inner,'#fff','#bbb',0.5))
for c in cores: s.append(poly(c,'#cbd5e1','#475569',1))
col={0:'#fde68a',1:'#bbf7d0',2:'#bfdbfe',3:'#fbcfe8'}
for w in L['walls']:
    if w['thickness']>0:
        b=LineString(w['path']).buffer(w['thickness']/2,cap_style=2)
        s.append(poly(b,'#1f2937'))
    else:
        a=tx(*w['path'][0]); b=tx(*w['path'][-1])
        s.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#9ca3af" stroke-width="1" stroke-dasharray="3,2"/>')
for d in L['doors']:
    x,y=tx(*d['at']); s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{"#dc2626" if d["kind"]=="entrance" else "#2563eb"}"/>')
for lb in L['labels']:
    x,y=tx(*lb['at']); u=lb.get('unit')
    fill='#111' if u is None else '#333'
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="9" text-anchor="middle" fill="{fill}">{lb["type"][:4]}{"" if u is None else u}</text>')
s.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(s))
print('wrote plan.svg')
