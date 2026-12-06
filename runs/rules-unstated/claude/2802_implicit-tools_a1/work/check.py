import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=json.load(open('in.json')); L=json.load(open('layout.json'))
O=Polygon(d['outline']); F=L['facade']
band=O.difference(O.buffer(-F,join_style=2))
solids=[band]; lines=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: solids.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: lines.append(ls)
cores=[Polygon(c['polygon']) for c in d['cores']]
S=unary_union(solids+cores)
free=O.difference(S)
# split by zero lines
from shapely.ops import split
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for ln in lines:
    np_=[]
    for p in parts:
        r=split(p,ln.buffer(0.001)) if False else split(p,ln)
        np_+=list(r.geoms)
    parts=np_
areas={}; used=set(); cov=0
fig,ax=plt.subplots(figsize=(10,22))
for x,y in O.exterior.coords: pass
ax.plot(*O.exterior.xy,'k',lw=0.5)
for p in parts: ax.fill(*p.exterior.xy,color='#ddeeff',ec='k',lw=0.3)
for lab in L['labels']:
    pt=Point(lab['at']); hit=[i for i,p in enumerate(parts) if p.contains(pt)]
    if not hit: print("LABEL MISS",lab); continue
    i=hit[0]
    if i in used: print("DUP",lab)
    used.add(i)
    a=parts[i].area; key=lab.get('unit','pub')
    if lab['type']!='balcony': areas[key]=areas.get(key,0)+a
    cov+=a
    ax.text(*lab['at'],f"{lab['type'][:4]}\n{a:.1f}",fontsize=6,ha='center')
for i,p in enumerate(parts):
    if i not in used and p.area>0.05: print("unlabelled",round(p.area,2),p.representative_point())
for dd in L['doors']:
    ax.plot(*dd['at'],'ro' if dd['kind']=='entrance' else 'bo',ms=3)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=110)
print({k:round(v,1) for k,v in areas.items()})
wallsarea=S.intersection(O).area
print("coverage",(cov+wallsarea)/O.area)
