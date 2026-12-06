import json
from build import outline, cores, facade_band
from check import cells, label_cells
obj=json.load(open('/home/agent/work/layout.json'))
# svg coords: flip y. bounds
minx,miny,maxx,maxy=outline.bounds
W=int((maxx-minx)*40)+40; H=int((maxy-miny)*40)+40
def T(x,y): return (round((x-minx)*40+20,1), round((maxy-y)*40+20,1))
def pts(coords): return ' '.join(f'{T(x,y)[0]},{T(x,y)[1]}' for x,y in coords)
cmap={'living':'#ffe8a3','kitchen':'#ffd0a0','bedroom':'#cfe8ff','bathroom':'#d8f0d8','corridor':'#f0f0f0','storeroom':'#e8d8f0'}
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="white"/>']
for g in (facade_band.geoms if facade_band.geom_type=='MultiPolygon' else [facade_band]):
    s.append(f'<polygon points="{pts(g.exterior.coords)}" fill="#bbbbbb"/>')
for lab,c in label_cells:
    col=cmap.get(lab['type'],'#f5f5f5')
    if lab.get('unit') is None: col='#d9d9d9'
    s.append(f'<polygon points="{pts(c.exterior.coords)}" fill="{col}"/>')
for c in cores:
    s.append(f'<polygon points="{pts(c.exterior.coords)}" fill="#777777" stroke="black"/>')
    for h in c.interiors:
        s.append(f'<polygon points="{pts(h.coords)}" fill="white" stroke="black"/>')
for w in obj['walls']:
    p=w['path']; t=w['thickness']
    d='M '+' L '.join(f'{T(x,y)[0]},{T(x,y)[1]}' for x,y in p)
    s.append(f'<path d="{d}" stroke="black" stroke-width="{max(0.6,t*40)}" fill="none"/>')
for lab,c in label_cells:
    cx,cy=T(*c.representative_point().coords[0])
    s.append(f'<text x="{cx}" y="{cy}" font-size="9" text-anchor="middle">{lab["type"]} {lab.get("unit","pub")} {c.area:.1f}</text>')
for d in obj['doors']:
    x,y=T(*d['at']); s.append(f'<circle cx="{x}" cy="{y}" r="3" fill="red"/>')
s.append(f'<polygon points="{pts(outline.exterior.coords)}" fill="none" stroke="black" stroke-width="2"/>')
s.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(s))
print('saved svg')
