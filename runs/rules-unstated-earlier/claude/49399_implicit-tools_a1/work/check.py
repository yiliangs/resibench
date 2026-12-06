import json
from geo import d
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
o=json.load(open('layout.json')); F=o['facade']
P=Polygon(d['outline']); inner=P.buffer(-F,join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
W=o['walls']
wg=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in W if w['thickness']>0])
free=inner.difference(wg).difference(cores)
geoms=list(free.geoms)
for w in W:
    if w['thickness']==0:
        z=LineString(w['path']); n=[]
        for g in geoms: n+=list(split(g,z).geoms)
        geoms=n
geoms=[g for g in geoms if g.area>0.01]
name={}
for l in o['labels']:
    for i,g in enumerate(geoms):
        if g.contains(Point(l['at'])): name[i]=f"{l['type']}/{l.get('unit','P')}"
for i,g in enumerate(geoms):
    if i not in name: print('unlabeled',g.area)
# rooms touching cores w/o wall
for i,g in enumerate(geoms):
    if g.distance(cores)<0.01 and not name[i].endswith('/P'): print('CORE TOUCH',name[i])
import math
for dr in o['doors']:
    p=Point(dr['at'])
    best=min(W,key=lambda w:LineString(w['path']).distance(p))
    ls=LineString(best['path']); 
    # direction of segment nearest
    pts=best['path']; bi=None;bd=9
    for a,b in zip(pts,pts[1:]):
        dd=LineString([a,b]).distance(p)
        if dd<bd: bd=dd;bi=(a,b)
    a,b=bi; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L; tx,ty=dx/L,dy/L
    off=best['thickness']/2+0.08
    res=[]
    for sgn in (1,-1):
        ok=[]
        for e in (-dr['width']/2+0.02,0,dr['width']/2-0.02):
            q=Point(p.x+sgn*nx*off+tx*e,p.y+sgn*ny*off+ty*e)
            h=[name.get(i,'?') for i,g in enumerate(geoms) if g.contains(q)]
            ok.append(h[0] if h else 'X')
        res.append(ok)
    flag='' if all(len(set(r))==1 and r[0]!='X' for r in res) else '  <-- PROBLEM'
    print(dr['kind'],dr['width'],res[0][1],'|',res[1][1],flag, bd>0.02 and 'OFFWALL' or '')
tot={}
for i,g in enumerate(geoms):
    tot[name[i].split('/')[1]]=tot.get(name[i].split('/')[1],0)+g.area
print({k:round(v,1) for k,v in tot.items()})
print(len(o['walls']),len(o['labels']),len(o['doors']))
