import verify_json as v
from geom import OUTLINE
S=18
minx,miny,maxx,maxy=v.outline.bounds
W=(maxx-minx)*S+20; H=(maxy-miny)*S+20
def X(x): return (x-minx)*S+10
def Y(y): return (maxy-y)*S+10
col={'living':'#cfe8ff','bedroom':'#ffe9c7','kitchen':'#d6f5d6','bathroom':'#e6d6f5','corridor':'#f5f5c7','storeroom':'#f0d6d6','balcony':'#d6f0f0'}
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
parts.append(f'<rect width="{W}" height="{H}" fill="white"/>')
# outline
pts=' '.join(f'{X(x)},{Y(y)}' for x,y in OUTLINE)
parts.append(f'<polygon points="{pts}" fill="none" stroke="black" stroke-width="3"/>')
# rooms
for pp in v.polys:
    lab=v.label_of(pp) or ('unused',None)
    c=col.get(lab[0],'#dddddd')
    pts=' '.join(f'{X(x)},{Y(y)}' for x,y in pp.exterior.coords)
    parts.append(f'<polygon points="{pts}" fill="{c}" stroke="#888" stroke-width="0.5"/>')
    cc=pp.representative_point()
    parts.append(f'<text x="{X(cc.x)}" y="{Y(cc.y)}" font-size="7" text-anchor="middle">{lab[0][:4]}{lab[1] if lab[1] is not None else ""}</text>')
# cores
for c in v.cores:
    pts=' '.join(f'{X(x)},{Y(y)}' for x,y in c.exterior.coords)
    parts.append(f'<polygon points="{pts}" fill="#999" stroke="black" stroke-width="1"/>')
# walls
for w in v.d['walls']:
    if w['thickness']<=0: continue
    pts=' '.join(f'{X(x)},{Y(y)}' for x,y in w['path'])
    parts.append(f'<polyline points="{pts}" fill="none" stroke="black" stroke-width="{max(1,w["thickness"]*S)}"/>')
# doors
for dr in v.d['doors']:
    x,y=dr['at']; c='red' if dr['kind']=='entrance' else 'green'
    parts.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="3" fill="{c}"/>')
parts.append('</svg>')
open('/home/agent/work/layout.svg','w').write('\n'.join(parts))
print('svg written')
