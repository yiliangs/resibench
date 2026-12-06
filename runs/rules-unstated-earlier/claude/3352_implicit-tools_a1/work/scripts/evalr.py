import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
d=json.load(open('/home/agent/work/scripts/input.json'))
L=json.load(open(sys.argv[1]))
O=Polygon(d['outline'])
inner=O.buffer(-L['facade'],join_style=2)
cores=[]
for c in d['cores']:
    p=c['polygon']
    P=Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    cores.append(Polygon(P.exterior))
free=inner.difference(unary_union(cores))
wb=[];zl=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wb.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls)
sp=free.difference(unary_union(wb))
polys=list(sp.geoms) if hasattr(sp,'geoms') else [sp]
# split by zero lines
for z in zl:
    np=[]
    for p in polys:
        if p.intersects(z):
            r=split(p,z); np+= [g for g in r.geoms]
        else: np.append(p)
    polys=np
labs={}
unl=[]
for i,p in enumerate(polys):
    ls=[l for l in L['labels'] if p.contains(Point(l['at']))]
    if len(ls)!=1:
        if p.area>0.05: unl.append((i,round(p.area,2),len(ls),[round(v,2) for v in p.representative_point().coords[0]], [l['type'] for l in ls]))
    for l in ls: labs.setdefault(id(l),[]).append(i)
for l in L['labels']:
    if id(l) not in labs: print('LABEL IN NO SPACE',l)
print('unlabelled/multi spaces:',unl)
units={}
rooms=[]
for i,p in enumerate(polys):
    ls=[l for l in L['labels'] if p.contains(Point(l['at']))]
    if len(ls)==1:
        l=ls[0]; rooms.append((l.get('unit','pub'),l['type'],round(p.area,2)))
        if 'unit' in l and l['type']!='balcony': units[l['unit']]=units.get(l['unit'],0)+p.area
for r in sorted(rooms,key=str): print(r)
for u in sorted(units): print('unit',u,round(units[u],1),'target',d['programme'][u]['net_area'])
# doors
for dr in L['doors']:
    pt=Point(dr['at'])
    near=[p for p in polys if p.distance(pt)<0.45]
    print('door',dr['at'],dr['kind'],'touch spaces', len(near))
import math
def lab_at(pt):
    for p in polys:
        if p.contains(pt):
            ls=[l for l in L['labels'] if p.contains(Point(l['at']))]
            return [ (l['type'],l.get('unit')) for l in ls]
    return None
for dr in L['doors']:
    pt=Point(dr['at']); best=None
    for w in L['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path']); dd=ls.distance(pt)
        if best is None or dd<best[0]: best=(dd,w,ls)
    dd,w,ls=best
    s=ls.project(pt); a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
    tx,ty=b.x-a.x,b.y-a.y; n=math.hypot(tx,ty); nx,ny=-ty/n,tx/n
    o=w['thickness']/2+0.1
    s1=lab_at(Point(pt.x+nx*o,pt.y+ny*o)); s2=lab_at(Point(pt.x-nx*o,pt.y-ny*o))
    print(dr['kind'],dr['at'],round(dd,3),s1,s2)
