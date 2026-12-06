import json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
d=json.load(open('input.json'))
L=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
O=Polygon(d['outline'])
f=L['facade']
inner=O.buffer(-f, join_style=2)
wallg=[]
for w in L['walls']:
    p=w['path']; t=w['thickness']
    if t<=0: continue
    if p[0]==p[-1] and len(p)>3:
        g=Polygon(p).exterior.buffer(t/2, join_style=2)
    else:
        g=LineString(p).buffer(t/2, cap_style=2, join_style=2)
    wallg.append(g)
W=unary_union(wallg)
cores=[]
for c in d['cores']:
    pg=c['polygon']
    cores.append(Polygon(pg) if isinstance(pg,list) else Polygon(pg['exterior'],pg['holes']))
C=unary_union(cores)
free=inner.difference(W).difference(C)
# zero walls split
zl=[LineString(w['path']) for w in L['walls'] if w['thickness']<=0]
if zl:
    from shapely.ops import split
    lines=unary_union([free.boundary]+zl)
    faces=[p for p in polygonize(lines) if free.contains(p.representative_point())]
else:
    faces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
print('faces',len(faces))
lab={}
areas={}
used=[]
for i,fc in enumerate(faces):
    hits=[l for l in L['labels'] if fc.contains(Point(l['at']))]
    if len(hits)!=1:
        if fc.area>0.05 or hits: print('face',i,'area %.2f'%fc.area,'labels',len(hits), [round(c,2) for c in fc.representative_point().coords[0]], hits)
        continue
    l=hits[0]; used.append(fc)
    k=(l.get('unit'),l['type'])
    areas.setdefault(l.get('unit'),[]).append((l['type'],round(fc.area,2)))
for l in L['labels']:
    if not any(fc.contains(Point(l['at'])) for fc in faces): print('label not in face',l)
tot=0
for u in sorted(areas, key=lambda x:(x is None, x)):
    net=sum(a for t,a in areas[u] if t!='balcony')
    tgt=[p['net_area'] for p in d['programme'] if p['unit_index']==u]
    print(u, 'net %.1f'%net, tgt, areas[u])
cov=unary_union(used+[W.intersection(O),C.intersection(O),O.difference(inner)])
for i,cg in enumerate(cores):
    a=cg.intersection(W).area
    if a>1e-3: print('wall overlaps core',i,d['cores'][i]['type'],round(a,4))
print('coverage %.3f'%(cov.area/O.area))
# doors
for dr in L['doors']:
    pt=Point(dr['at'])
    if not W.buffer(0.01).contains(pt): print('door not in wall',dr)
# door connectivity
import math
from shapely.geometry import Point as P
def space_at(pt):
    for l in L['labels']:
        for fc in faces:
            if fc.contains(P(l['at'])) and fc.contains(P(pt)): return (l.get('unit'),l['type'])
    for i,cg in enumerate(cores):
        if cg.buffer(0.05).contains(P(pt)): return ('core',d['cores'][i]['type'])
    return None
for dr in L['doors']:
    pt=P(dr['at']); best=None
    for w in L['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path'])
        if ls.distance(pt)<0.05:
            for a,b in zip(w['path'],w['path'][1:]):
                s=LineString([a,b])
                if s.distance(pt)<0.05 and (best is None or s.distance(pt)<best[3]): best=(a,b,w["thickness"],s.distance(pt))
    a,b,t,_=best
    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=t/2+0.15
    s1=space_at((pt.x+nx*off,pt.y+ny*off)); s2=space_at((pt.x-nx*off,pt.y-ny*off))
    # check wall segment length near door
    print(dr['kind'],dr['width'],s1,s2)
