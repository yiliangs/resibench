import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from collections import defaultdict

data=json.load(open('/home/agent/work/input.json'))
out=json.load(open('/home/agent/work/layout.json'))
O=Polygon(data['outline']); F=out['facade']
inner=O.buffer(-F,join_style=2)
cores=[]
for c in data['cores']:
    p=c['polygon']; cores.append((c['type'],Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)))
C=unary_union([p for _,p in cores])
wallsegs=[]
bands=[]
for w in out['walls']:
    ls=LineString(w['path']); t=w['thickness']
    if t>0: bands.append(ls.buffer(t/2,cap_style=2,join_style=2))
    for a,b in zip(w['path'][:-1],w['path'][1:]):
        wallsegs.append((np.array(a),np.array(b),t))
WB=unary_union(bands)
free=inner.difference(C).difference(WB)
spaces=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]

def space_of(pt):
    hit=[s for s in spaces if s.contains(Point(pt))]
    return max(hit,key=lambda g:g.area) if hit else None

# label map
labmap={}
for lab in out['labels']:
    s=space_of(lab['at'])
    labmap[id(s)]=(lab['type'],lab.get('unit'))

# door openings
openings=[]
door_info=[]
for dr in out['doors']:
    p=np.array(dr['at']); w=dr['width']
    best=None;bd=1e9
    for a,b,t in wallsegs:
        if t<=0: continue
        ab=b-a; L=np.linalg.norm(ab)
        if L<1e-9: continue
        u=ab/L; n=np.array([-u[1],u[0]])
        rel=p-a; along=rel@u; perp=abs(rel@n)
        if -0.02<=along<=L+0.02 and perp<bd:
            bd=perp; best=(a,u,n,t,along,L)
    if best is None or bd>0.12:
        door_info.append((dr,'NO WALL',None,None)); continue
    a,u,n,t,along,L=best
    # opening rectangle: along wall width w, across thickness t+0.04
    c=a+u*along
    hw=w/2; ht=t/2+0.03
    rect=Polygon([c-u*hw-n*ht, c+u*hw-n*ht, c+u*hw+n*ht, c-u*hw+n*ht])
    openings.append(rect)
    # which closed spaces does it touch
    touch=[s for s in spaces if s.intersects(rect)]
    door_info.append((dr,'ok',bd,[labmap.get(id(s),('?',None)) for s in touch]))

OB=unary_union(openings)
openfree=inner.difference(C).difference(WB.difference(OB))
# include cores as connectable: components of openfree plus cores touching openings
comps=[g for g in (openfree.geoms if hasattr(openfree,'geoms') else [openfree])]
def comp_of(pt):
    for i,g in enumerate(comps):
        if g.contains(Point(pt)) or g.distance(Point(pt))<0.05: return i
    return None
print('=== DOORS ===')
for dr,st,d,touch in door_info:
    print(dr['kind'],dr['at'],st, ('perp=%.3f'%d if d is not None else ''), touch)
print('=== CONNECTIVITY (components incl cores) ===')
# stair component
stair=[p for t,p in cores if t=='staircase'][0]
sc=None
for i,g in enumerate(comps):
    if g.distance(stair)<0.15: sc=i;break
print('stair comp',sc)
for lab in out['labels']:
    ci=comp_of(lab['at'])
    print('  u%s %-9s comp=%s %s'%(lab.get('unit'),lab['type'],ci, 'OK' if ci==sc else '*** DISCONNECTED'))
print('=== FACADE ACCESS (habitable rooms) ===')
facade_band=O.difference(inner)
for lab in out['labels']:
    if lab['type'] in ('living','bedroom','kitchen','dining'):
        s=space_of(lab['at'])
        touch=s.distance(facade_band)<0.02
        print('  u%s %-9s facade=%s'%(lab.get('unit'),lab['type'],touch))
print('=== corridor widths ===')
for lab in out['labels']:
    if lab['type']=='corridor' and lab.get('unit') is None:
        s=space_of(lab['at']); print('  public corridor area',round(s.area,2),'bounds',tuple(round(b,2) for b in s.bounds))
