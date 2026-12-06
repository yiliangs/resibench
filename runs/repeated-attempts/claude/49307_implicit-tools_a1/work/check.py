import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
from geo import O,S1,S2
L=json.load(open('layout.json'))
P=Polygon(O); free=P.buffer(-L['facade'],join_style=2)
for c in (S1,S2): free=free.difference(Polygon(c))
solid=[];zero=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: solid.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls.buffer(0.0005,cap_style=2))
sp=free.difference(unary_union(solid))
sp=sp.difference(unary_union(zero)) if zero else sp
faces=list(sp.geoms) if hasattr(sp,'geoms') else [sp]
used=set(); tot={}
for lb in L['labels']:
    pt=Point(lb['at']); f=[i for i,g in enumerate(faces) if g.contains(pt)]
    if not f: print('LABEL IN WALL',lb); continue
    i=f[0]
    if i in used: print('DUP',lb)
    used.add(i); a=faces[i].area
    print(lb.get('unit'),lb['type'],round(a,1))
    if lb['type']!='balcony': tot[lb.get('unit')]=tot.get(lb.get('unit'),0)+a
for i,g in enumerate(faces):
    if i not in used and g.area>0.05: print('UNLABELED',round(g.area,2),g.representative_point())
print({k:round(v,1) for k,v in tot.items()})
# doors
for d in L['doors']:
    pt=Point(d['at'])
    ws=[w for w in L['walls'] if LineString(w['path']).distance(pt)<0.02]
    if not ws: print('DOOR NOT ON WALL',d)
import math
lab={}
for lb in L['labels']:
    for i,g in enumerate(faces):
        if g.contains(Point(lb['at'])): lab[i]=f"{lb['type']}{lb.get('unit','')}"
def face_at(pt):
    for i,g in enumerate(faces):
        if g.contains(pt): return i
edges=[]
for d in L['doors']:
    pt=Point(d['at'])
    w=min(L['walls'],key=lambda w:LineString(w['path']).distance(pt))
    ls=LineString(w['path']); s=ls.project(pt); a=ls.interpolate(s-0.05); b=ls.interpolate(s+0.05)
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n; o=w['thickness']/2+0.05
    f1=face_at(Point(pt.x+nx*o,pt.y+ny*o)); f2=face_at(Point(pt.x-nx*o,pt.y-ny*o))
    # check door fits within wall segment shared
    print(d['kind'],lab.get(f1),'<->',lab.get(f2))
    edges.append((f1,f2))
# zero walls connect
import itertools
for i,j in itertools.combinations(lab,2):
    if faces[i].distance(faces[j])<0.01: 
        if (i,j) not in edges and (j,i) not in edges: pass
