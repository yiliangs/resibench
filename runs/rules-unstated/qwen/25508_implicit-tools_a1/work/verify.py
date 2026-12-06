import json
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
DATA=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(DATA['outline']); cores=[Polygon(c['polygon']) for c in DATA['cores']]
fac=L['facade']
interior=outline.buffer(-fac)
wp=[]; zl=[]
for w in L['walls']:
    ln=LineString(w['path']); t=w['thickness']
    assert t<=0.45
    if t<=0: zl.append(ln)
    else: wp.append(ln.buffer(t/2,cap_style=2,join_style=2))
free=interior.difference(unary_union(cores)).difference(unary_union(wp))
for z in zl: free=free.difference(z.buffer(1e-4,cap_style=2))
regs=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
ua={0:0,1:0}; pub=0; bal=0; used=[]
for lb in L['labels']:
    p=Point(lb['at']); hit=[r for r in regs if r.contains(p)]
    assert hit, ('miss',lb)
    r=max(hit,key=lambda r:r.area); used.append(r); a=r.area
    un=lb.get('unit')
    if lb['type']=='balcony': bal+=a
    elif un is None: pub+=a
    else: ua[un]+=a
    print(f"{lb['type']:9} u={un} {a:6.2f}")
unused=free.difference(unary_union(used))
print('net0',round(ua[0],2),'net1',round(ua[1],2),'pub',round(pub,2),'bal',round(bal,2))
print('coverage',round(1-unused.area/outline.area,4),'unused',round(unused.area,3))
# door on-wall check
for d in L['doors']:
    p=Point(d['at']); ok=False
    for w in L['walls']:
        if w['thickness']<=0: continue
        if LineString(w['path']).distance(p)<=w['thickness']/2+0.02: ok=True;break
    assert ok, ('door off wall',d)
print('all doors on walls; labels',len(L['labels']),'doors',len(L['doors']),'walls',len(L['walls']))
