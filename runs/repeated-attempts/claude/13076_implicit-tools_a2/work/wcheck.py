import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import d
o=json.load(open('layout.json'))
out=Polygon(d['outline']); f=o['facade']
inner=out.buffer(-f,join_style=2)
ws=[LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2) for w in o['walls']]
C=unary_union([Polygon(k['polygon']) for k in d['cores']])
free=inner.difference(unary_union(ws)).difference(C)
ps=list(free.geoms)
lab={}
for i,l in enumerate(o['labels']):
    h=[j for j,p in enumerate(ps) if p.contains(Point(l['at']))]
    assert len(h)==1,l
    lab[h[0]]=(l['type'],l.get('unit'))
tot={}
for j,(t,u) in lab.items(): tot[u]=tot.get(u,0)+ps[j].area
print({k:round(v,2) for k,v in tot.items()})
for j,p in enumerate(ps):
    if j not in lab: print('unl',round(p.area,3))
# doors
for dd in o['doors']:
    P=Point(dd['at'])
    best=None
    for w in o['walls']:
        ls=LineString(w['path']); dist=ls.distance(P)
        if best is None or dist<best[0]: best=(dist,w,ls)
    dist,w,ls=best
    s=ls.project(P); a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(s+0.01)
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=w['thickness']/2+0.08
    sides=[]
    for sg in (1,-1):
        q=Point(P.x+sg*nx*off,P.y+sg*ny*off)
        h=[lab.get(j,'?') for j,p in enumerate(ps) if p.contains(q)]
        sides.append(h)
    # check door width fits: both ends
    ok=[]
    for e in (-dd['width']/2,dd['width']/2):
        q=ls.interpolate(s+e)
        ok.append([lab.get(j,'?') for j,p in enumerate(ps) if Point(q.x+nx*off,q.y+ny*off).within(p) or Point(q.x-nx*off,q.y-ny*off).within(p)])
    print(dd['kind'],round(dist,3),sides,'ends:',ok)
print('--- adjacency')
items=list(lab.items())
for j,(t,u) in items:
    for k,(t2,u2) in items:
        if j<k and u!=u2 and ps[j].distance(ps[k])<0.1: print('close',t,u,t2,u2,round(ps[j].distance(ps[k]),3))
    for kk in d['cores']:
        dd=ps[j].distance(Polygon(kk['polygon']))
        if dd<0.1: print('core',t,u,kk['type'],round(dd,3))
