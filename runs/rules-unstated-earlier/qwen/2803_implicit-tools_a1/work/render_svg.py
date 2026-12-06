import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, transform
exec(open('/home/agent/work/build.py').read().split("# ---- free space model")[0])
lay=json.load(open('/home/agent/work/layout.json'))
# actual cores XY
act=unary_union([p for _,p in cores])
# wall-core overlap check
ov=0
for w in lay['walls']:
    if w['thickness']<=0: continue
    ls=LineString(w['path']); b=ls.buffer(w['thickness']/2,cap_style=2,join_style=2)
    ov+=b.intersection(act).area
print('total wall/actual-core overlap area',round(ov,3))
# SVG
S=28
def X(x): return x*S
def Y(y): return (27-y)*S
W=int(22*S); H=int(27.5*S)
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
parts.append(f'<rect width="{W}" height="{H}" fill="white"/>')
def poly(pts,fill,stroke='none',sw=0,op=1):
    p=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in pts)
    parts.append(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
poly(inp['outline'],'#eee','#333',1)
inner_xy=transform(inv,inner)
poly(list(inner_xy.exterior.coords),'#fff')
for t,p in cores:
    poly(list(p.exterior.coords),'#c9d6df','#567',0.5)
for w in lay['walls']:
    pts=w['path']; t=w['thickness']
    p=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in pts)
    col='#222' if t>0 else '#bbb'
    sw=max(t*S,1) if t>0 else 1
    parts.append(f'<polyline points="{p}" fill="none" stroke="{col}" stroke-width="{sw:.1f}"/>')
cols={'living':'#e8f5e9','kitchen':'#fff3e0','bedroom':'#e3f2fd','bathroom':'#f3e5f5','corridor':'#fffde7','storeroom':'#efebe9'}
for lb in lay['labels']:
    x,y=lb['at']; t=lb['type']
    parts.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{cols.get(t,"#ddd")}" stroke="#333" stroke-width="0.5"/>')
    parts.append(f'<text x="{X(x)+4:.1f}" y="{Y(y):.1f}" font-size="9" font-family="sans-serif">{t[:4]}{lb.get("unit","")}</text>')
for d in lay['doors']:
    x,y=d['at']
    parts.append(f'<rect x="{X(x)-3:.1f}" y="{Y(y)-3:.1f}" width="6" height="6" fill="{"red" if d["kind"]=="entrance" else "orange"}"/>')
parts.append('</svg>')
open('/home/agent/work/layout.svg','w').write('\n'.join(parts))
print('svg written')
