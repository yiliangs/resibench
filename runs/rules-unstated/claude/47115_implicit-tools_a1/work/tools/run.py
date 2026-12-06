import json,sys
sys.path.insert(0,'tools')
from rot import *
from sim import simulate
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon
inp=json.load(open('input.json'))
loc=json.load(open('local_layout.json'))
names=sorted({l.get('unit') for l in loc['labels'] if l.get('unit') is not None})
umap=json.load(open('umap.json')) if len(sys.argv)>1 else {n:i for i,n in enumerate(names)}
def g(p): q=inv(p); return [round(q[0],2),round(q[1],2)]
out={'facade':0.3,'walls':[{'path':[g(p) for p in w['path']],'thickness':w['thickness']} for w in loc['walls']],
     'labels':[], 'doors':[{'at':g(d['at']),'width':d['width'],'kind':d['kind']} for d in loc['doors']]}
for l in loc['labels']:
    d={'at':g(l['at']),'type':l['type']}
    if l.get('unit') is not None: d['unit']=umap[l['unit']]
    out['labels'].append(d)
json.dump(out,open('layout.json','w'))
res,units,cov,band,Wl,cores,faces=simulate(out,inp)
inv_map={v:k for k,v in umap.items()}
prog={p['unit_index']:p for p in inp['programme']}
tot=0
for u in sorted(units,key=lambda x:(x is None,x)):
    a=sum(x[1] for x in units[u]); tot+=a
    nm=inv_map.get(u,'PUBLIC')
    tgt=prog[u]['net_area'] if u is not None else ''
    rm=prog[u]['rooms'] if u is not None else ''
    print(nm,u,rm,round(a,1),tgt,units[u])
print('coverage',round(cov,4))
fig,ax=plt.subplots(figsize=(30,12))
def draw(geom,**kw):
    gs=geom.geoms if hasattr(geom,'geoms') else [geom]
    for gg in gs:
        if gg.geom_type!='Polygon': continue
        ax.fill(*zip(*[fwd(p) for p in gg.exterior.coords]),**kw)
        for h in gg.interiors: ax.fill(*zip(*[fwd(p) for p in h.coords]),color='white')
import random
cols={}
for lb,fc in res:
    u=lb.get('unit'); c=cols.setdefault(u,(random.random()*.5+.5,random.random()*.5+.5,random.random()*.5+.5)) if u is not None else (1,1,.6)
    draw(fc,color=c)
    x,y=fwd(fc.representative_point().coords[0])
    ax.text(x,y,'%s\n%s\n%.1f'%(inv_map.get(u,''),lb['type'][:4],fc.area),fontsize=7,ha='center',va='center')
draw(band,color='k'); draw(Wl,color='0.3'); draw(cores,color='r',alpha=.5)
for d in out['doors']:
    x,y=fwd(d['at']); ax.plot(x,y,'o',color='g' if d['kind']=='room' else 'b',ms=5)
ax.set_aspect('equal'); ax.set_xlim(-6,62); ax.set_ylim(16.5,36)
plt.savefig('plan.png',dpi=70,bbox_inches='tight')
