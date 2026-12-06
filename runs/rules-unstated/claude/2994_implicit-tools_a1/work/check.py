import json,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=json.load(open('in.json')); o=json.load(open('layout.json'))
outline=Polygon(d['outline'])
inner=outline.buffer(-o['facade'],join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
wg=[]
for w in o['walls']:
    ls=LineString(w['path']); t=w['thickness']
    wg.append(ls.buffer(t/2,cap_style=2,join_style=2) if t>0 else ls.buffer(0.001,cap_style=2))
wu=unary_union(wg)
free=inner.difference(wu).difference(cores)
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
fig,ax=plt.subplots(figsize=(18,12))
ax.fill(*outline.exterior.xy,color='#ddd')
for g in (wu.geoms if hasattr(wu,'geoms') else [wu]): ax.fill(*g.exterior.xy,color='k')
for g in cores.geoms: ax.fill(*g.exterior.xy,color='r')
units={}; used=0
for p in parts:
    labs=[l for l in o['labels'] if p.contains(Point(l['at']))]
    if p.area>0.05:
        ax.fill(*p.exterior.xy,alpha=0.4)
    if not labs:
        print('UNLABELLED',round(p.area,2),p.centroid); continue
    if len(labs)>1: print('MULTI',labs)
    l=labs[0]; used+=p.area
    c=p.representative_point()
    ax.text(c.x,c.y,f"{l['type']}{l.get('unit','')}\n{p.area:.1f}",ha='center',fontsize=8)
    print(l['type'],l.get('unit'),round(p.area,2), 'minw',round(2*p.buffer(0).minimum_rotated_rectangle.area/ p.minimum_rotated_rectangle.length,2) )
    if l['type']!='balcony' and 'unit' in l: units[l['unit']]=units.get(l['unit'],0)+p.area
for l in o['labels']:
    if not any(p.contains(Point(l['at'])) for p in parts): print('LABEL IN WALL',l)
for dd in o['doors']:
    ax.plot(*dd['at'],'go',ms=6)
print({k:round(v,1) for k,v in units.items()})
cov=(outline.area-inner.area)+wu.intersection(outline).difference(cores).area+cores.area+used
print('coverage',cov/outline.area)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=70)
