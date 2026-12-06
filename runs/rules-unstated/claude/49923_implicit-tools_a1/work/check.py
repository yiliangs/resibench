import build as B_, sim, json
from build import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
W,L,D=B_.build(B_.pl,B_.pr)
res,unl,P,I,WU,cp=sim.simulate(W,L,D,fac=FAC,show=False)
spaces=[(u,t,g) for u in res for t,a,g in res[u]]
def space_at(pt):
    for u,t,g in spaces:
        if g.buffer(0.02).contains(Point(pt)): return (u,t)
    return None
import numpy as np
for (pt,wd,kind) in D:
    # find wall containing pt
    best=None
    for path,t in W:
        ls=LineString(path)
        if ls.distance(Point(pt))<0.02 and t>0: best=(ls,t)
    if not best: print('NO WALL',pt); continue
    ls,t=best
    # direction
    proj=ls.project(Point(pt)); a=ls.interpolate(max(proj-0.01,0)); b=ls.interpolate(min(proj+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx/=n; dy/=n
    nx,ny=-dy,dx
    off=t/2+0.05
    sides=[]
    for sgn in (1,-1):
        ss=set()
        for k in (-wd/2+0.02,0,wd/2-0.02):
            ss.add(space_at((pt[0]+dx*k+sgn*nx*off, pt[1]+dy*k+sgn*ny*off)))
        sides.append(ss)
    ok=all(len(s)==1 and None not in s for s in sides)
    print(kind,wd,[round(x,2) for x in pt],sides, '' if ok else '<<<<<')
fig,ax=plt.subplots(figsize=(22,11))
x,y=P.exterior.xy; ax.plot(x,y,'k')
for g in (WU.geoms if hasattr(WU,'geoms') else [WU]):
    x,y=g.exterior.xy; ax.fill(x,y,color='gray')
x,y=cp.exterior.xy if not hasattr(cp,'geoms') else (None,None)
for g in (cp.geoms if hasattr(cp,'geoms') else [cp]):
    x,y=g.exterior.xy; ax.fill(x,y,color='orange')
cols=['#fbb','#bfb','#bbf','#ffb','#fbf','#bff',None]
for u,t,g in spaces:
    x,y=g.exterior.xy; ax.fill(x,y,color=cols[u] if u is not None else '#ddd',alpha=.7)
    c=g.representative_point(); ax.text(c.x,c.y,f'{t[:4]}{u}\n{g.area:.1f}',fontsize=7,ha='center')
for (pt,wd,kind) in D:
    ax.plot(*pt,'r^' if kind=='entrance' else 'bo',ms=5)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=80,bbox_inches='tight')
