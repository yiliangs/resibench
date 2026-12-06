import json
from inp import D
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
L=json.load(open('layout.json'))
out=Polygon(D['outline'])
inner=out.buffer(-L['facade'],join_style=2)
ws=[]; zs=[]
for w in L['walls']:
    ln=LineString(w['path'])
    if w['thickness']>0: ws.append(ln.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zs.append(ln)
cores=[Polygon(c['polygon']) if isinstance(c['polygon'],list) else Polygon(c['polygon']['exterior'],c['polygon']['holes']) for c in D['cores']]
free=inner.difference(unary_union(ws+cores))
# split by zero walls
from shapely.ops import split
geoms=list(getattr(free,'geoms',[free]))
for z in zs:
    ng=[]
    for g in geoms:
        if g.intersects(z):
            ng+=list(split(g,z.buffer(0.0005).exterior if False else z).geoms)
        else: ng.append(g)
    geoms=ng
used=set(); tot={}
for lb in L['labels']:
    p=Point(lb['at']); hit=[i for i,g in enumerate(geoms) if g.contains(p)]
    if len(hit)!=1: print('LABEL PROBLEM',lb,hit); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i); a=geoms[i].area
    print(f"{lb['type']:10s} {lb.get('unit','-')} {a:6.2f}")
    if 'unit' in lb: tot[lb['unit']]=tot.get(lb['unit'],0)+a
print(tot)
for i,g in enumerate(geoms):
    if i not in used and g.area>0.05: print('unlabeled',round(g.area,3),g.representative_point())
# doors
for d in L['doors']:
    p=Point(d['at']); n=[w for w in L['walls'] if LineString(w['path']).distance(p)<0.02]
    if not n: print('door not on wall',d)
import numpy as np
lab={}
for lb in L['labels']:
    p=Point(lb['at'])
    for i,g in enumerate(geoms):
        if g.contains(p): lab[i]=f"{lb['type']}{lb.get('unit','P')}"
for d in L['doors']:
    p=Point(d['at']); w=min(L['walls'],key=lambda w:LineString(w['path']).distance(p))
    ln=LineString(w['path']); s=ln.project(p); a=np.array(ln.interpolate(s-0.05).coords[0]); b=np.array(ln.interpolate(s+0.05).coords[0])
    t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]]); off=w['thickness']/2+0.1
    side=[]
    for sg in (1,-1):
        q=Point(np.array(d['at'])+sg*off*n)
        side.append(next((lab.get(i,'?') for i,g in enumerate(geoms) if g.contains(q)),'none'))
    # opening fits?
    seg=LineString([np.array(d['at'])-t*d['width']/2,np.array(d['at'])+t*d['width']/2])
    print(d['kind'],side)
