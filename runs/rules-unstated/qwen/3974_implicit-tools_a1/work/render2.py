import json, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
data=json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
out=json.load(open('/home/agent/work/layout.json'))
theta=math.atan2(1.39,11.92);c,s=math.cos(theta),math.sin(theta)
def tl(p):
    x,y=p[0]-6.32,p[1];return(x*c+y*s,-x*s+y*c)
outline=[tl(p) for p in data['outline']]
cores=[[tl(p) for p in co['polygon']] for co in data['cores']]
walls=[([tl(p) for p in w['path']],w['thickness']) for w in out['walls']]
labels=[(tl(l['at']),l['type'],l.get('unit')) for l in out['labels']]
doors=[(tl(d['at']),d['width'],d['kind']) for d in out['doors']]
loc=Polygon(outline);inter=loc.buffer(-out['facade'])
wu=unary_union([LineString(p).buffer(t/2,cap_style=2,join_style=2) if t>0 else LineString(p) for p,t in walls])
cu=unary_union([Polygon(p) for p in cores])
free=inter.difference(wu).difference(cu)
col={'living':'#f4d35e','kitchen':'#ee964b','bedroom':'#a8dadc','bathroom':'#457b9d','corridor':'#e8e8e8','storeroom':'#cdb4db','balcony':'#b5e48c'}
fig,ax=plt.subplots(figsize=(9,12))
fb=loc.difference(inter)
for g in (fb.geoms if hasattr(fb,'geoms') else [fb]):
    ax.add_patch(MP(list(g.exterior.coords),closed=True,fc='#999',ec='none'))
for g in free.geoms:
    typ=None;unit=None;area=g.area
    for (lx,ly),t,u in labels:
        if g.contains(Point(lx,ly)):typ=t;unit=u;break
    fc=col.get(typ,'#fff') if typ else '#f8f8f8'
    ax.add_patch(MP(list(g.exterior.coords),closed=True,fc=fc,ec='#888',lw=0.5))
    cen=g.representative_point()
    if typ:
        ax.text(cen.x,cen.y,f"{typ}\n{'' if unit is None else 'U'+str(unit)+' '}{area:.1f}",ha='center',va='center',fontsize=7)
for p in cores: ax.add_patch(MP(p,closed=True,fc='#444',ec='none'))
for p,t in walls:
    if t>0:
        xs=[q[0] for q in p];ys=[q[1] for q in p]
        ax.plot(xs,ys,color='#111',lw=t*28,solid_capstyle='projecting')
for (x,y),w,k in doors:
    ax.add_patch(Circle((x,y),0.12,color='red' if k=='entrance' else 'green',zorder=5))
ax.add_patch(MP(outline,closed=True,fill=False,ec='k',lw=1.5))
ax.set_xlim(-5.5,13);ax.set_ylim(-1,23);ax.set_aspect('equal');ax.axis('off')
plt.tight_layout();plt.savefig('/home/agent/work/plan.png',dpi=110)
print("ok")
