import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('in.json')); L=json.load(open('layout.json'))
O=Polygon(d['outline']); F=L['facade']
cores=[]
for cr in d['cores']:
    p=cr['polygon']; cores.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
inner=O.buffer(-F,join_style=2)
band=O.difference(inner)
wl=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0]
lines=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
free=inner.difference(unary_union(wl)).difference(unary_union(cores))
for ln in lines:
    free=free.difference(ln.buffer(0.001,cap_style=2))
pieces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
from shapely import affinity
R=lambda g:affinity.rotate(g,-58.8,origin=(0,0))
areas={}; used=set(); res=[]
for lb in L['labels']:
    pt=Point(lb['at']); hit=[i for i,p in enumerate(pieces) if p.contains(pt)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i); a=pieces[i].area; res.append((lb,pieces[i]))
    u=lb.get('unit'); areas[u]=areas.get(u,0)+a
    print(lb['type'],u,round(a,2))
for i,p in enumerate(pieces):
    if i not in used and p.area>0.05: print('unlabeled',round(p.area,2),R(p.representative_point()))
print({k:round(v,1) for k,v in areas.items()})
cov=unary_union([p for _,p in res]+cores+wl+[band]).intersection(O).area/O.area
print('coverage',cov)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely import affinity
R=lambda g:affinity.rotate(g,-58.8,origin=(0,0))
fig,ax=plt.subplots(figsize=(14,14))
cols={0:'#fdd',1:'#dfd',2:'#ddf',3:'#ffd',None:'#ddd'}
for lb,p in res:
    g=R(p); 
    for gg in (g.geoms if hasattr(g,'geoms') else [g]):
        x,y=gg.exterior.xy; ax.fill(x,y,color=cols[lb.get('unit')],ec='k',lw=.5)
    c=R(Point(lb['at'])); ax.text(c.x,c.y,f"{lb['type'][:4]}{lb.get('unit','')}\n{p.area:.1f}",fontsize=8,ha='center')
for g in wl+cores:
    g=R(g)
    for gg in (g.geoms if hasattr(g,'geoms') else [g]):
        x,y=gg.exterior.xy; ax.fill(x,y,color='#555')
for dr in L['doors']:
    c=R(Point(dr['at'])); ax.plot(c.x,c.y,'o',color='red' if dr['kind']=='entrance' else 'orange',ms=8)
x,y=R(O).exterior.xy; ax.plot(x,y,'k'); x,y=R(inner).exterior.xy; ax.plot(x,y,'k',lw=.5)
ax.set_aspect('equal'); ax.grid(True,alpha=.3); ax.set_xticks(range(4,29)); ax.set_yticks(range(-13,10)); plt.savefig('plan.png',dpi=60)
