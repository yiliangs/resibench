import json
from geo import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon,LineString,Point
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from check import *
fig,ax=plt.subplots(figsize=(14,14))
col={0:'#fdd',1:'#dfd',2:'#ddf',None:'#eee'}
for g in [walls]+[c for c in cp]:
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        xs,ys=zip(*[toL(c) for c in q.exterior.coords]); ax.fill(xs,ys,color='k' if g is walls else 'gray')
for j,p in enumerate(polys):
    if j in lab:
        l=lab[j][0]; xs,ys=zip(*[toL(c) for c in p.exterior.coords]); ax.fill(xs,ys,color=col[l.get('unit')])
        c=toL(p.representative_point().coords[0]); ax.text(c[0],c[1],f"{l['type'][:4]}\n{p.area:.1f}",fontsize=8,ha='center')
xs,ys=zip(*[toL(c) for c in O+[O[0]]]); ax.plot(xs,ys,'k')
for dr in d['doors']:
    x,y=toL(dr['at']); ax.plot(x,y,'o',color='r' if dr['kind']=='entrance' else 'orange')
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=60)
