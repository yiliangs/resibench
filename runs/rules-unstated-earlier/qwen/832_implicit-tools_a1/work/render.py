import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
data=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
plate=Polygon(data['outline']); FAC=L['facade']
inner=plate.buffer(-FAC,join_style=2); facade_band=plate.difference(inner)
cores=[Polygon(c['polygon']) for c in data['cores']]
bands=[];zero=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2,cap_style=2 if not ls.is_ring else 1))
    else: zero.append(ls)
free=plate.difference(unary_union([facade_band,unary_union(bands),unary_union(cores)]))
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
final=[]
for c in comps:
    parts=[c]
    for z in zero:
        nn=[]
        for p in parts:
            nn.extend(list(split(p,z).geoms) if p.intersects(z) else [p])
        parts=nn
    final.extend([f for f in parts if f.area>0.05])
def comp_of(pt):
    p=Point(pt)
    for c in final:
        if c.contains(p): return c
    return None
cols={'living':'#fff3b0','bedroom':'#cfe8ff','kitchen':'#f3d0ff','bathroom':'#c9f0c9','corridor':'#e6e6e6','storeroom':'#ffd9c0'}
minx,miny,maxx,maxy=plate.bounds
W=900; sc=W/(maxx-minx); H=int((maxy-miny)*sc)
def T(x,y): return ( (x-minx)*sc, H-(y-miny)*sc )
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">']
svg.append(f'<rect width="{W}" height="{H}" fill="white"/>')
def pathstr(coords):
    return 'M '+' L '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in coords)+' Z'
for c in cores:
    svg.append(f'<path d="{pathstr(c.exterior.coords)}" fill="#999" stroke="#333"/>')
for lab in L['labels']:
    c=comp_of(lab['at'])
    if c is None: continue
    col=cols.get(lab['type'],'#fff') if 'unit' in lab else '#bbbbbb'
    svg.append(f'<path d="{pathstr(c.exterior.coords)}" fill="{col}" stroke="none"/>')
for w in L['walls']:
    p=w['path']; pts=' L '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in p)
    lw=max(0.6,w['thickness']*sc)
    svg.append(f'<path d="M {pts}" fill="none" stroke="#222" stroke-width="{lw:.1f}"/>')
svg.append(f'<path d="{pathstr(plate.exterior.coords)}" fill="none" stroke="#000" stroke-width="3"/>')
for lab in L['labels']:
    x,y=T(*lab['at']); t=lab['type'][:3]+(str(lab['unit']) if 'unit' in lab else '')
    svg.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="11" text-anchor="middle" fill="#000">{t}</text>')
for d in L['doors']:
    x,y=T(*d['at']); svg.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3" fill="{"red" if d["kind"]=="entrance" else "blue"}"/>')
svg.append('</svg>')
open('/home/agent/work/layout.svg','w').write('\n'.join(svg))
print('wrote layout.svg',W,H)
