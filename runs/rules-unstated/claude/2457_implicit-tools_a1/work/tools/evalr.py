import sys,json; sys.path.insert(0,'/home/agent/work/tools')
from common import *
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def evaluate(L, png=None, local=True):
    f=L['facade']
    T=(lambda p:p) if local else rot
    out=outline
    band=out.difference(out.buffer(-f,join_style=2))
    wb=[]
    for w in L['walls']:
        pts=[T(p) for p in w['path']]
        if w['thickness']>0: wb.append(LineString(pts).buffer(w['thickness']/2,cap_style=2,join_style=2))
        else: wb.append(LineString(pts).buffer(0.005,cap_style=2))
    W=unary_union(wb)
    C=unary_union([p for t,p in cores])
    free=out.difference(band).difference(W).difference(C)
    polys=list(free.geoms) if hasattr(free,'geoms') else [free]
    res={}; lab=set()
    for lb in L['labels']:
        pt=Point(T(lb['at']))
        hit=[i for i,p in enumerate(polys) if p.contains(pt)]
        if not hit: print('LABEL MISS',lb); continue
        i=hit[0]
        if i in lab: print('DUP LABEL',lb)
        lab.add(i); res[i]=lb
    unused=sum(p.area for i,p in enumerate(polys) if i not in lab)
    print('unused %.2f (%.1f%%)'%(unused,100*unused/out.area))
    for i,p in enumerate(polys):
        if i not in lab and p.area>0.05: print('  unlabelled',round(p.area,2),[round(v,2) for v in p.centroid.coords[0]])
    ua={}
    for i,lb in res.items():
        u=lb.get('unit','pub'); ua.setdefault(u,[]).append((lb['type'],round(polys[i].area,2)))
    for u,v in sorted(ua.items(),key=str):
        net=sum(a for t,a in v if t!='balcony' and u!='pub')
        print(u,round(net,2),v)
    if png:
        fg,ax=plt.subplots(figsize=(16,14))
        for g in [band,W]:
            for q in (g.geoms if hasattr(g,'geoms') else [g]):
                x,y=q.exterior.xy; ax.fill(x,y,color='0.3')
        for t,p in cores:
            x,y=p.exterior.xy; ax.fill(x,y,color='orange',alpha=.5)
        cols={'living':'#ffd','kitchen':'#fdd','bedroom':'#ddf','bathroom':'#dff','corridor':'#eee','storeroom':'#ddd','balcony':'#dfd','dining':'#fed'}
        for i,lb in res.items():
            p=polys[i]; x,y=p.exterior.xy; ax.fill(x,y,color=cols[lb['type']])
            c=p.representative_point(); ax.text(c.x,c.y,'%s\n%s %.1f'%(lb['type'][:4],lb.get('unit','P'),p.area),ha='center',fontsize=8)
        for dd in L['doors']:
            q=T(dd['at']); ax.plot(q[0],q[1],'o',color='red' if dd['kind']=='entrance' else 'blue')
        ax.set_aspect('equal'); plt.savefig(png,dpi=60)
    return polys,res
