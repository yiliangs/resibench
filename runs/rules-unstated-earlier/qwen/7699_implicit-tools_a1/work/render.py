import json, harness as H
from shapely.geometry import Point
design=json.load(open('/home/agent/work/design_ts.json'))
layout=H.build(design)
rooms=H.extract_rooms(layout); ar=H.assign(rooms,layout['labels'])
cols={0:'#cfe8ff',1:'#d8f5d0',2:'#ffe6c7',None:'#eeeeee'}
sc=14; Wd=int(33*sc); Hd=int(50*sc)
def X(x): return x*sc
def Y(y): return Hd-y*sc
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}">']
svg.append(f'<rect width="{Wd}" height="{Hd}" fill="white"/>')
# outline
ox,oy=H.OUTLINE.exterior.coords.xy
svg.append('<polygon points="'+' '.join(f'{X(a):.1f},{Y(b):.1f}' for a,b in zip(ox,oy))+'" fill="none" stroke="black" stroke-width="3"/>')
# rooms
for p,lab in ar:
    u=lab.get('unit') if lab else None
    c=cols.get(u,'#fdd') if lab else '#f5f5f5'
    xx,yy=p.exterior.coords.xy
    svg.append('<polygon points="'+' '.join(f'{X(a):.1f},{Y(b):.1f}' for a,b in zip(xx,yy))+f'" fill="{c}" stroke="#888" stroke-width="0.5"/>')
    if lab:
        cx,cy=p.centroid.x,p.centroid.y
        svg.append(f'<text x="{X(cx):.1f}" y="{Y(cy):.1f}" font-size="9" text-anchor="middle">{lab["type"][:4]}{"" if u is None else u}</text>')
        svg.append(f'<text x="{X(cx):.1f}" y="{Y(cy)+10:.1f}" font-size="8" text-anchor="middle" fill="#555">{p.area:.1f}</text>')
# cores
for typ,cp in H.CORES:
    xx,yy=cp.exterior.coords.xy
    svg.append('<polygon points="'+' '.join(f'{X(a):.1f},{Y(b):.1f}' for a,b in zip(xx,yy))+'" fill="#999" stroke="black" stroke-width="1"/>')
# walls
for w in layout['walls']:
    if w['thickness']>0:
        pts=w['path']
        svg.append('<polyline points="'+' '.join(f'{X(a):.1f},{Y(b):.1f}' for a,b in pts)+f'" fill="none" stroke="black" stroke-width="{max(w["thickness"]*sc,1):.1f}"/>')
    else:
        pts=w['path']
        svg.append('<polyline points="'+' '.join(f'{X(a):.1f},{Y(b):.1f}' for a,b in pts)+'" fill="none" stroke="blue" stroke-width="1" stroke-dasharray="3,2"/>')
# doors
for d in layout['doors']:
    x,y=d['at']
    c='red' if d['kind']=='entrance' else 'green'
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{c}"/>')
svg.append('</svg>')
open('/home/agent/work/layout.svg','w').write('\n'.join(svg))
print('wrote layout.svg')
