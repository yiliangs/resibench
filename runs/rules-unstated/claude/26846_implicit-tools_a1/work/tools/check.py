import json,sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'/home/agent/work/tools')
J=json.load(open('/home/agent/work/layout.json'))
exec(open('/home/agent/work/tools/gen.py').read().split('a=math.atan2')[0])
out=Polygon(O); core=Polygon(CORE)
inner=out.buffer(-J['facade'],join_style=2)
solid=[core]; zl=[]
for wl in J['walls']:
    ls=LineString(wl['path'])
    if wl['thickness']>0: solid.append(ls.buffer(wl['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls)
free=inner.difference(unary_union(solid))
geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
pieces=[]
for g in geoms:
    from shapely.ops import split
    ps=[g]
    for z in zl:
        nps=[]
        for q in ps: nps+=list(split(q,z).geoms)
        ps=nps
    pieces+=[q for q in ps if q.area>0.01]
units={}
fig,ax=plt.subplots(figsize=(12,12))
ax.plot(*out.exterior.xy,'k'); ax.fill(*core.exterior.xy,color='gray')
for s in solid[1:]:
    for gg in (s.geoms if hasattr(s,'geoms') else [s]): ax.fill(*gg.exterior.xy,color='k')
used=0
for p in pieces:
    labs=[lb for lb in J['labels'] if p.contains(Point(lb['at']))]
    if len(labs)!=1: print('piece area %.2f labels %d'%(p.area,len(labs)), p.representative_point()); 
    for lb in labs:
        print(lb.get('unit'),lb['type'],round(p.area,2))
        if lb['type']!='balcony': units[lb.get('unit')]=units.get(lb.get('unit'),0)+p.area
        ax.fill(*p.exterior.xy,alpha=0.3); ax.text(*lb['at'],'%s\n%.1f'%(lb['type'][:4],p.area),fontsize=8,ha='center')
    if labs: used+=p.area
print(units)
cov=(out.area-free.area+used)/out.area; print('coverage',cov)
for dd in J['doors']: ax.plot(*dd['at'],'ro')
ax.set_aspect('equal'); plt.savefig('/home/agent/work/tools/plan.png',dpi=80)
