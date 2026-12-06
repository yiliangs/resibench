import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import d
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
lay=json.load(open('layout.json'))
P=Polygon(d['outline']); F=lay['facade']
inner=P.buffer(-F,join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
wl=[]
for wa in lay['walls']:
    t=wa['thickness']; ls=LineString(wa['path'])
    wl.append(ls.buffer(max(t,0.01)/2,cap_style=2,join_style=2))
walls=unary_union(wl)
free=inner.difference(walls).difference(unary_union(cores))
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
labs=lay['labels']; units={}
fig,ax=plt.subplots(figsize=(14,14))
ax.plot(*P.exterior.xy,'k')
for g in cores: ax.fill(*g.exterior.xy,color='k')
cols={0:'#fcc',1:'#cfc',2:'#ccf',None:'#ff9'}
used=0
for c in comps:
    ls=[l for l in labs if c.contains(Point(l['at']))]
    if c.area<0.05: continue
    if not ls: print('UNLABELLED',round(c.area,2),c.representative_point()); ax.fill(*c.exterior.xy,color='red',alpha=.5); continue
    if len(ls)>1: print('MULTI',[l['type'] for l in ls])
    l=ls[0]; u=l.get('unit'); used+=c.area
    if l['type']!='balcony': units[u]=units.get(u,0)+c.area
    ax.fill(*c.exterior.xy,color=cols[u] if l['type']!='balcony' else '#ddd')
    ax.text(*c.representative_point().coords[0],f"{l['type'][:4]}{u if u is not None else ''}\n{c.area:.1f}",ha='center',fontsize=8)
    print(u,l['type'],round(c.area,2))
for l in labs:
    if not any(c.contains(Point(l['at'])) for c in comps): print('BAD LABEL',l)
for dr in lay['doors']:
    p=Point(dr['at']); ax.plot(*dr['at'],'o',color='r' if dr['kind']=='entrance' else 'b')
    if not walls.buffer(0.01).contains(p): print('DOOR not in wall',dr)
print({k:round(v,1) for k,v in units.items()})
cov=(P.area-(free.area-used))/P.area
print('coverage',round(cov,3))
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=70)
