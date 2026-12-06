import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
D=json.load(open('inp.json')); O=json.load(open('layout.json'))
P=json.load(open('params.json')) if False else None
OUT=Polygon(D['outline'])
inner=OUT.buffer(-O['facade'],join_style=2)
ws=[]
for w in O['walls']:
    t=w['thickness'] or 0.002
    ws.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
cores=unary_union([Polygon(c['polygon']) for c in D['cores']])
free=inner.difference(unary_union(ws)).difference(cores)
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tg={p['unit_index']:p['net_area'] for p in D['programme']}
ua={};used=set()
for lb in O['labels']:
    pt=Point(lb['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print('LABEL IN WALL',lb); continue
    i=hit[0]
    if i in used: print('DUP label',lb)
    used.add(i); a=polys[i].area
    print(f"{lb['type']:10s} {lb.get('unit','-')} {a:6.2f}")
    if lb['type']!='balcony' and 'unit' in lb: ua[lb['unit']]=ua.get(lb['unit'],0)+a
for i,p in enumerate(polys):
    if i not in used and p.area>0.05: print('UNLABELLED',round(p.area,2),p.representative_point())
for k in sorted(ua): print('unit',k,round(ua[k],1),'target',tg[k])
# doors in walls?
for d in O['doors']:
    pt=Point(d['at'])
    if not any(w.buffer(0.01).contains(pt) for w in ws): print('door not in wall',d)
wu=unary_union(ws)
for c in D['cores']:
    ov=Polygon(c['polygon']).intersection(wu).area
    if ov>0.01: print('wall-core overlap',c['type'],round(ov,3))
import numpy as np
lab={}
for lb in O['labels']:
    pt=Point(lb['at'])
    for i,p in enumerate(polys):
        if p.contains(pt): lab[i]=f"{lb['type']}{lb.get('unit','')}"
cp=[Polygon(c['polygon']) for c in D['cores']]
for i,p in enumerate(polys):
    if i in lab and lab[i][-1].isdigit():
        for c in cp:
            if p.distance(c)<0.02: print('UNIT TOUCHES CORE',lab[i])
for d in O['doors']:
    pt=np.array(d['at'])
    for w in O['walls']:
        pth=np.array(w['path'],float); ok=False
        for a,b in zip(pth[:-1],pth[1:]):
            v=b-a; L_=np.linalg.norm(v); u=v/L_; n=np.array([-u[1],u[0]])
            s=np.dot(pt-a,u); off=abs(np.dot(pt-a,n))
            if -0.01<s<L_+0.01 and off<max(w['thickness'],0.02)/2+0.01:
                h=d['width']/2; tt=w['thickness']/2+0.05
                r=Polygon([pt-u*h-n*tt,pt+u*h-n*tt,pt+u*h+n*tt,pt-u*h+n*tt])
                hit=[lab.get(i,'?') for i,p in enumerate(polys) if p.intersection(r).area>0.01]
                print('door',d['kind'],hit); ok=True; break
        if ok: break
