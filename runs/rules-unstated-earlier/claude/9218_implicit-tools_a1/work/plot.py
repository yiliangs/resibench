import json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sim import *
lay=load('layout.json'); polys,out=sim(lay,False)
fig,ax=plt.subplots(figsize=(12,12)); cols={0:'#fbb',1:'#bbf',2:'#bfb','-':'#ddd'}
for u,t,a,h in out:
    x,y=polys[h].exterior.xy; ax.fill(x,y,color=cols[u]); c=polys[h].representative_point(); ax.text(c.x,c.y,f'{t[:4]}\n{a}',fontsize=7,ha='center')
x,y=Polygon(O).exterior.xy; ax.plot(x,y,'k')
for c in (ST,EL): x,y=Polygon(c).exterior.xy; ax.fill(x,y,color='#888')
for d in lay['doors']: ax.plot(*d['at'],'ro' if d['kind']=='entrance' else 'mo',ms=4)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=80)
