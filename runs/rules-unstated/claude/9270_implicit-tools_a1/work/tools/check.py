import json,sys
sys.path.insert(0,'/home/agent/work')
from inp import outline,cores
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
L=json.load(open('/home/agent/work/layout.json'))
O=Polygon(outline); f=L['facade']
band=O.difference(O.buffer(-f,join_style=2))
ws=[LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2) for w in L['walls']]
C=[Polygon(c['polygon']) for c in cores]
free=O.difference(unary_union([band]+ws+C))
polys=list(free.geoms)
fig,ax=plt.subplots(figsize=(14,14))
cols={0:'#f4c',1:'#4cf',2:'#fc4',3:'#4f8','pub':'#ccc'}
tot={}
used=set()
for lb in L['labels']:
    pt=Point(lb['at']); i=[k for k,p in enumerate(polys) if p.contains(pt)]
    if not i: print('MISS',lb); continue
    p=polys[i[0]]; used.add(i[0]); u=lb.get('unit','pub')
    tot[u]=tot.get(u,0)+p.area
    ax.fill(*p.exterior.xy,color=cols[u],alpha=0.5)
    ax.text(*lb['at'],f"{lb['type'][:4]}{u}\n{p.area:.1f}",fontsize=7,ha='center')
for k,p in enumerate(polys):
    if k not in used: print('unlab',round(p.area,3)); ax.fill(*p.exterior.xy,color='r')
ax.fill(*band.exterior.xy,fill=False)
for w in ws: 
    for g in (w.geoms if w.geom_type=='MultiPolygon' else [w]): ax.fill(*g.exterior.xy,color='k')
for c in C: ax.fill(*c.exterior.xy,color='#888')
for d in L['doors']: ax.plot(*d['at'],'o',color='r' if d['kind']=='entrance' else 'b')
ax.set_aspect('equal'); plt.savefig('/home/agent/work/plan.png',dpi=80)
print({k:round(v,1) for k,v in tot.items()})
