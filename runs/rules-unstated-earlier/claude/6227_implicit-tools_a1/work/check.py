import json,math
from collections import defaultdict
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('in.json')); Lo=json.load(open('layout.json'))
out=Polygon(d['outline'])
band=out.difference(out.buffer(-Lo['facade'],join_style=2))
solids=[band]
for w in Lo['walls']:
    if w['thickness']>0: solids.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
cores=[Polygon(c['polygon']) for c in d['cores']]
solid=unary_union(solids+cores)
free=out.difference(solid)
# zero walls split
zl=[LineString(w['path']) for w in Lo['walls'] if w['thickness']==0]
if zl:
    free=free.difference(unary_union([z.buffer(0.001,cap_style=2) for z in zl]))
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
sp={}
for i,p in enumerate(parts):
    labs=[l for l in Lo['labels'] if p.contains(Point(l['at']))]
    sp[i]=(p,labs)
unit_area=defaultdict(float); 
for i,(p,labs) in sp.items():
    if len(labs)!=1:
        if p.area>0.05: print('space',i,'area',round(p.area,2),'labels',[(l['type'],l.get('unit')) for l in labs], p.representative_point())
        continue
    l=labs[0]
    if l['type']!='balcony' and 'unit' in l: unit_area[l['unit']]+=p.area
    print(l.get('unit'),l['type'],round(p.area,2))
for l in Lo['labels']:
    if not any(p.contains(Point(l['at'])) for p,_ in sp.values()): print('label in wall',l)
prog={p['unit_index']:p['net_area'] for p in d['programme']}
for u in sorted(unit_area): print('unit',u,round(unit_area[u],1),'target',prog[u])
# doors: find spaces on both sides
def lid(i): 
    labs=sp[i][1]; return (labs[0]['type'],labs[0].get('unit')) if labs else None
for dr in Lo['doors']:
    pt=Point(dr['at'])
    near=[i for i,(p,labs) in sp.items() if p.distance(pt)<0.2 and labs]
    print('door',dr['kind'],[lid(i) for i in near])
print('--- door segment check')
for dr in Lo['doors']:
    pt=Point(dr['at']); best=None
    for w in Lo['walls']:
        ls=LineString(w['path'])
        if ls.distance(pt)<0.02: best=w;break
    if not best: print('door not on wall',dr);continue
    ls=LineString(best['path']); s=ls.project(pt)
    # local direction
    p1=ls.interpolate(max(s-0.01,0)); p2=ls.interpolate(min(s+0.01,ls.length))
    dx,dy=p2.x-p1.x,p2.y-p1.y; n=math.hypot(dx,dy); dx/=n;dy/=n
    w2=dr['width']/2; off=best['thickness']/2+0.03
    ok=True
    for sg in (1,-1):
        a1=(pt.x-dx*w2-dy*off*sg, pt.y-dy*w2+dx*off*sg); a2=(pt.x+dx*w2-dy*off*sg, pt.y+dy*w2+dx*off*sg)
        seg=LineString([a1,a2])
        if not any(p.buffer(1e-6).contains(seg) for p,_ in sp.values()): ok=False
    if not ok: print('door blocked',dr)
print('done')
# walls endpoints inside outline
for w in Lo['walls']:
    for q in w['path']:
        if not out.buffer(1e-3).contains(Point(q)): print('wall end outside',q)
