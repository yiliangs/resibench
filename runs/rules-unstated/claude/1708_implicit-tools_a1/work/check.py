import json, sys
from geo import o, cores
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
lay=json.load(open('layout.json'))
P=Polygon(o); F=lay['facade']
inner=P.buffer(-F,join_style=2)
cp=[Polygon(v) for v in cores.values()]
cu=unary_union(cp)
wb=[]; zero=[]
for wl in lay['walls']:
    ls=LineString(wl['path'])
    if wl['thickness']>0: wb.append(ls.buffer(wl['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls.buffer(0.002,cap_style=2))
WU=unary_union(wb)
free=inner.difference(WU).difference(cu).difference(unary_union(zero))
faces=list(free.geoms) if hasattr(free,'geoms') else [free]
area={}; used=set()
fig,ax=plt.subplots(figsize=(10,18))
ax.fill(*P.exterior.xy,color='#ccc')
ax.fill(*inner.exterior.xy,color='white')
for c in cp: ax.fill(*c.exterior.xy,color='k')
for g in (WU.geoms if hasattr(WU,'geoms') else [WU]): ax.fill(*g.exterior.xy,color='#555')
cols=['#f9c','#9cf','#cf9',None]
for lb in lay['labels']:
    pt=Point(lb['at']); hit=[i for i,f in enumerate(faces) if f.contains(pt)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i); f=faces[i]; u=lb.get('unit')
    a=f.area; area[u]=area.get(u,0)+a
    ax.fill(*f.exterior.xy,color=cols[u] if u is not None else '#ff9',alpha=.6)
    ax.text(*lb['at'],f"{lb['type'][:4]}{'' if u is None else u}\n{a:.1f}",fontsize=7,ha='center')
    print(f"{str(u):5}{lb['type']:10}{a:6.1f}  minw~{2*f.area/f.length:.2f}")
un=[f.area for i,f in enumerate(faces) if i not in used]
print('unlabeled',[round(x,2) for x in un if x>0.01], 'sum',round(sum(un),2))
print({k:round(v,1) for k,v in area.items()})
for d in lay['doors']:
    x,y=d['at']; ax.plot(x,y,'o',color='r' if d['kind']=='entrance' else 'b',ms=5)
    if not WU.buffer(0.01).contains(Point(x,y)) : print('door not in wall',d)
cov=(P.area-sum(un))/P.area; print('coverage',round(cov,3))
# walls overlapping cores
for c in cp:
    if WU.intersection(c).area>1e-4: print('wall overlaps core',WU.intersection(c).area)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=80)
