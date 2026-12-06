import json
import numpy as np
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
import build2 as b

layout=b.build()
comps,res=b.simulate(layout)
bands=[LineString(w['path']).buffer(w['thickness']/2 if w['thickness']>0 else 0.002,cap_style=2,join_style=2) for w in layout['walls']]
U=unary_union(bands)
cores=[Polygon(c['polygon']) for c in b.DATA['cores']]

# doors on walls?
print('=== doors on wall centrelines ===')
for d in layout['doors']:
    pt=Point(d['at'])
    on=U.contains(pt)
    if not on: print('NOT on wall:',d)
print('all doors on walls:', all(U.contains(Point(d['at'])) for d in layout['doors']))

# stair door connects corridor<->stair core
print('=== stair/lift door sides ===')
for s,w,wd,k,a in b.DOORS:
    if abs(w-10.247)<0.01 or abs(w-(b.E1_E+0.087))<0.01 or abs(w-(b.E2_E+0.087))<0.01:
        n=np.array([0.,1.]) if a=='s' else np.array([1.,0.])
        mid=np.array([s,w])
        print(round(s,2),round(w,2), b.occupant(mid+n*0.12), b.occupant(mid-n*0.12))

# facade contact per unit (unit cell touches outline boundary within 0.35)
print('=== facade contact ===')
boundary=b.OUTLINE.boundary
for u in range(4):
    touch=False
    for n,c in b.CELLS.items():
        if c['unit']!=u: continue
        inter=c['poly'].intersection(b.INTERIOR_SW)
        # convert cell to xy and check distance to outline boundary
        from shapely.ops import transform as st
        polyxy=st(lambda x,y,z=None:(b.P0[0]+x*b.e1[0]+y*b.e2[0], b.P0[1]+x*b.e1[1]+y*b.e2[1]), c['poly'])
        if polyxy.boundary.distance(boundary)<0.35:
            touch=True
    print('unit',u,'facade contact',touch)

# ---- SVG render ----
def xy(pt): return pt
W,H=700,820
xs=[p[0] for p in b.DATA['outline']]; ys=[p[1] for p in b.DATA['outline']]
minx,maxx=min(xs),max(xs); miny,maxy=min(ys),max(ys)
sc=760/max(maxx-minx,maxy-miny)
def T(x,y):
    return (40+(x-minx)*sc, H-40-(y-miny)*sc)
colors={0:'#cfe3ff',1:'#d6f5d6',2:'#ffe6cc',3:'#f3d6f5',None:'#eeeeee'}
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">']
svg.append(f'<rect width="{W}" height="{H}" fill="white"/>')
# rooms
for lab,area in res:
    pass
for c in comps:
    # find label
    typ=None;unit=None
    for l in layout['labels']:
        if c.contains(Point(l['at'])): typ=l['type'];unit=l.get('unit');break
    col=colors.get(unit,'#ffffff')
    pts=' '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in c.exterior.coords)
    svg.append(f'<polygon points="{pts}" fill="{col}" stroke="#999" stroke-width="0.5"/>')
# cores
for cp in cores:
    pts=' '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in cp.exterior.coords)
    svg.append(f'<polygon points="{pts}" fill="#888"/>')
# walls
for w in layout['walls']:
    pts=' '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in w['path'])
    svg.append(f'<polyline points="{pts}" fill="none" stroke="black" stroke-width="{max(1,w["thickness"]*sc):.1f}"/>')
# outline
pts=' '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in b.DATA['outline'])
svg.append(f'<polygon points="{pts}" fill="none" stroke="black" stroke-width="2"/>')
# doors
for d in layout['doors']:
    x,y=T(*d['at'])
    col='red' if d['kind']=='entrance' else 'blue'
    svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{col}"/>')
# labels
for l in layout['labels']:
    x,y=T(*l['at'])
    t=l['type'][:3]+(str(l['unit']) if 'unit' in l else '')
    svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="9" text-anchor="middle">{t}</text>')
svg.append('</svg>')
open('/home/agent/work/layout.svg','w').write('\n'.join(svg))
print('svg written')
