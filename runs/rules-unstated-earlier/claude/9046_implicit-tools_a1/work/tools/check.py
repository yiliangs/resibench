import json,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('tools/input.json')); lay=json.load(open('layout.json'))
P=Polygon(d['outline']); F=lay['facade']
inner=P.buffer(-F,join_style=2)
cores=[]
for c in d['cores']:
    pg=c['polygon']
    cores.append(Polygon(pg['exterior'],pg.get('holes',[])) if isinstance(pg,dict) else Polygon(pg))
    if isinstance(pg,dict): cores.append(Polygon(pg['exterior']))
CU=unary_union(cores)
solid=[];zero=[]
for wl in lay['walls']:
    ls=LineString(wl['path'])
    if wl['thickness']>0: solid.append(ls.buffer(wl['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls.buffer(0.001,cap_style=2))
WU=unary_union(solid)
free=inner.difference(WU).difference(CU).difference(unary_union(zero))
faces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
faces=[f for f in faces if f.area>0.05]
used={};tot={}
for lb in lay['labels']:
    p=Point(lb['at']); hit=[i for i,f in enumerate(faces) if f.contains(p)]
    if len(hit)!=1: print('LABEL PROBLEM',lb,hit); continue
    i=hit[0]
    if i in used: print('DUP face',lb,used[i])
    used[i]=lb
    u=lb.get('unit','pub'); tot[u]=tot.get(u,0)+faces[i].area
    print(f"{str(u):4} {lb['type']:10} {faces[i].area:6.2f}")
for i,f in enumerate(faces):
    if i not in used: print('UNLABELED face',round(f.area,2),[round(x,2) for x in f.representative_point().coords[0]])
tgt={p['unit_index']:p['net_area'] for p in d['programme']}
for u in sorted(tot,key=str): print(u,round(tot[u],1),tgt.get(u), (f"{100*(tot[u]/tgt[u]-1):+.1f}%" if u in tgt else ''))
# doors: check each door lies in a wall and separates two faces
allw=[(LineString(w['path']),w['thickness']) for w in lay['walls']]
for dr in lay['doors']:
    p=Point(dr['at'])
    ws=[(ls,t) for ls,t in allw if ls.distance(p)<0.02 and t>0]
    if not ws: print('DOOR not on wall',dr); continue
    ls,t=ws[0]
    # sample two points either side
    import numpy as np
    s=ls.project(p); a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=(dx*dx+dy*dy)**.5; nx,ny=-dy/n,dx/n
    sides=[]
    for sg in (1,-1):
        q=Point(p.x+sg*nx*(t/2+0.05),p.y+sg*ny*(t/2+0.05))
        h=[used.get(i,{}).get('type','?')+'/'+str(used.get(i,{}).get('unit','pub')) for i,f in enumerate(faces) if f.contains(q)]
        sides.append(h)
    # check door width fits along wall in both faces
    ok=True
    for sg in (1,-1):
        for e in (-1,1):
            ee=ls.interpolate(min(max(s+e*dr['width']/2,0),ls.length))
            q=Point(ee.x+sg*nx*(t/2+0.03),ee.y+sg*ny*(t/2+0.03))
            if not free.buffer(0.002).contains(q): ok=False
    print('door',dr['kind'],dr['width'],sides,'' if ok else 'WIDTH-CLIPPED')
