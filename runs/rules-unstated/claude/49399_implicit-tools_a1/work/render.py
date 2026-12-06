import sys,json
from geo import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict
def report(lay,local=True,png='plan.png'):
    out,inner,W,cores,rooms=build(lay,local)
    fig,ax=plt.subplots(figsize=(22,14))
    cols=['#fbd','#bdf','#fdb','#bfb']
    ax.fill(*out.exterior.xy,color='#333'); ax.fill(*inner.exterior.xy,color='white')
    for g in [W]+cores:
        gs=g.geoms if hasattr(g,'geoms') else [g]
        for q in gs: ax.fill(*q.exterior.xy,color='k' if g is W else '#666')
    ua=defaultdict(float); bal=defaultdict(float)
    for p,labs in rooms:
        polys=[p]
        if not labs:
            if p.area>0.05: print('UNLABELED',round(p.area,2),[round(v,2) for v in p.representative_point().coords[0]])
            c='yellow'
        elif len(labs)>1:
            print('MULTI',[l['type'] for l in labs]); c='red'
        else:
            l=labs[0]; u=l.get('unit')
            c=cols[u] if u is not None else '#ddd'
            if u is not None:
                if l['type']=='balcony': bal[u]+=p.area
                else: ua[u]+=p.area
            x,y=l['at']; ax.text(x,y,f"{l['type'][:4]}{'' if u is None else u}\n{p.area:.1f}",ha='center',va='center',fontsize=8)
        ax.fill(*p.exterior.xy,color=c,alpha=1)
    for dd in lay['doors']:
        x,y=dd['at']; ax.plot(x,y,'o',color='lime' if dd['kind']=='room' else 'red',ms=6)
    ax.set_aspect('equal'); ax.grid(True,alpha=0.3)
    import numpy as np
    ax.set_xticks(np.arange(0,31,1))
    ax.set_yticks(np.arange(0,19,1))
    plt.savefig(png,dpi=60,bbox_inches='tight')
    for u in sorted(ua): print('unit',u,'net',round(ua[u],1),'balc',round(bal[u],1))
    tot=sum(p.area for p,l in rooms if l)
    cov=(tot+W.intersection(out).area+sum(c.area for c in cores)+out.difference(inner).area)/out.area
    print('coverage(approx incl facade)',round(cov,3))
    return rooms
if __name__=='__main__':
    lay=json.load(open(sys.argv[1])); report(lay,local=len(sys.argv)<3)
