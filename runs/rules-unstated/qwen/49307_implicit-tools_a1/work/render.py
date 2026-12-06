import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, FancyArrow
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import OUT, CORES
L=json.load(open('/home/agent/work/layout.json'))
fig,ax=plt.subplots(figsize=(16,16))
ox,oy=OUT.exterior.xy; ax.plot(ox,oy,'k-',lw=2)
inner=OUT.buffer(-L['facade'])
walls=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2) for w in L['walls']]
WU=unary_union(walls)
free=inner.difference(WU).difference(unary_union(CORES))
comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.15]
cols={0:'#f4a3a3',1:'#a3c4f4',2:'#a3f4b0',3:'#f4e3a3',None:'#cccccc'}
lab=[(Point(l['at']),l['type'],l.get('unit')) for l in L['labels']]
for g in comps:
    u=None;t='?'
    for p,tt,uu in lab:
        if g.contains(p): u=uu;t=tt;break
    x,y=g.exterior.xy; ax.fill(x,y,color=cols.get(u,'#fff'),alpha=0.6,ec='none')
    c=g.representative_point(); ax.text(c.x,c.y,f'{t}\n{g.area:.0f}',ha='center',va='center',fontsize=6)
for w in L['walls']:
    xs=[p[0] for p in w['path']]; ys=[p[1] for p in w['path']]
    ax.plot(xs,ys,color='#222222',lw=w['thickness']*22,solid_capstyle='butt')
for C in CORES:
    x,y=C.exterior.xy; ax.fill(x,y,color='#888888')
    for h in C.interiors:
        x,y=h.xy; ax.fill(x,y,color='white')
for d in L['doors']:
    ax.plot(d['at'][0],d['at'][1],'o',color='red' if d['kind']=='entrance' else 'blue',ms=4)
ax.set_aspect('equal'); ax.set_title('floor 49307')
plt.tight_layout(); plt.savefig('/home/agent/work/plan.png',dpi=110)
print('saved')
