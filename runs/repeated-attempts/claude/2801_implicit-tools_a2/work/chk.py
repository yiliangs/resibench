from inp import D
import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from collections import defaultdict
o=json.load(open('layout.json'))
OL=Polygon(D['outline']); F=o['facade']
inner=OL.buffer(-F,join_style=2)
band=OL.difference(inner)
cores=[Polygon(c['polygon']) for c in D['cores']]
wb=[]
for w in o['walls']:
    if w['thickness']>0: wb.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: wb.append(LineString(w['path']).buffer(0.001,cap_style=2))
WU=unary_union(wb)
for i,(w,b) in enumerate(zip(o['walls'],wb)):
    for cc in cores:
        if b.intersection(cc).area>1e-4: print('wall',i,'hits core',b.intersection(cc).area)
free=inner.difference(WU).difference(unary_union(cores))
faces=list(free.geoms) if hasattr(free,'geoms') else [free]
area=defaultdict(float); used=set()
for lb in o['labels']:
    p=Point(lb['at']); hit=[i for i,f in enumerate(faces) if f.contains(p)]
    if not hit: print('label not in face',lb); continue
    i=hit[0]
    if i in used: print('face labelled twice',lb)
    used.add(i)
    print(lb.get('unit'),lb['type'],round(faces[i].area,2))
    area[lb.get('unit')]+=faces[i].area
print({k:round(v,1) for k,v in area.items()})
un=[round(f.area,2) for i,f in enumerate(faces) if i not in used]
print('unlabelled',sorted(un)[-10:], sum(un))
# doors inside walls
for d in o['doors']:
    p=Point(d['at'])
    if not (WU.buffer(0.01).contains(p) or band.contains(p)): print('door not in wall',d)
import numpy as np
fid=lambda p: next((i for i,f in enumerate(faces) if f.contains(Point(p))),None)
lab={}
for lb in o['labels']:
    lab[fid(lb['at'])]=(lb.get('unit'),lb['type'])
adj=defaultdict(set)
for d in o['doors']:
    p=np.array(d['at'])
    # find wall containing
    best=None
    for w in o['walls']:
        ls=LineString(w['path'])
        if ls.distance(Point(p))<0.03: best=w;break
    if best is None: print('no wall for door',d); continue
    ls=LineString(best['path']); t=ls.project(Point(p)); a=np.array(ls.interpolate(max(t-0.05,0)).coords[0]); b=np.array(ls.interpolate(t+0.05).coords[0])
    dv=(b-a)/np.linalg.norm(b-a); n=np.array([-dv[1],dv[0]]); off=best['thickness']/2+0.1
    sides=[fid(p+n*off),fid(p-n*off)]
    # check opening span inside both faces
    for sgn in (1,-1):
        for e in (-1,1):
            q=p+sgn*n*off+e*dv*d['width']/2
            if fid(q)!=sides[0 if sgn==1 else 1]: print('door span leaves face',d,lab.get(sides[0 if sgn==1 else 1]))
    print(d['kind'],[lab.get(x) for x in sides])
    adj[sides[0]].add(sides[1]); adj[sides[1]].add(sides[0])
# zero walls = open connections
for w in o['walls']:
    if w['thickness']==0:
        ls=LineString(w['path']); m=np.array(ls.interpolate(0.5,normalized=True).coords[0])
        a=np.array(w['path'][0]);b=np.array(w['path'][-1]);dv=(b-a)/np.linalg.norm(b-a);n=np.array([-dv[1],dv[0]])
        x,y=fid(m+n*0.05),fid(m-n*0.05); adj[x].add(y);adj[y].add(x); print('open',lab.get(x),lab.get(y))
start=[i for i,v in lab.items() if v[0] is None]
seen=set(start); st=list(start)
while st:
    i=st.pop()
    for j in adj[i]:
        if j not in seen: seen.add(j); st.append(j)
print('unreached',[lab[i] for i in lab if i not in seen])
for i,v in lab.items():
    for k,cc in enumerate(cores):
        dd=faces[i].distance(cc)
        if dd<0.005: print('touch',v,D['cores'][k]['type'],round(faces[i].intersection(cc.buffer(0.01)).length,2))
