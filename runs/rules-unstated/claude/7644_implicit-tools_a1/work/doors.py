from lib import *
import layout as LY
import numpy as np
walls=[]
for path,t in LY.W:
    for seg in clipw(path): walls.append((seg,t))
wpolys=[LineString(p).buffer(max(t,0.004)/2,cap_style=2,join_style=2) for p,t in walls]
solid=unary_union(wpolys+CORES)
free=INN.difference(solid); spaces=list(free.geoms)
names={}
for (pt,t,u) in LY.L:
    for i,g in enumerate(spaces):
        if g.contains(Point(pt)): names[i]=f'{t}{"P"+str(i) if u is None else u}'
def sp(p):
    for i,g in enumerate(spaces):
        if g.contains(Point(p)): return names.get(i,'?%d'%i)
    for i,c in enumerate(CORES):
        if c.contains(Point(p)): return 'core'
    return None
from collections import defaultdict
G=defaultdict(set)
for (pt,w,k) in LY.D:
    # find wall
    best=None
    for (p,t),wp in zip(walls,wpolys):
        ls=LineString(p)
        if ls.distance(Point(pt))<=t/2+1e-6 and t>0:
            # segment direction
            dd=ls.project(Point(pt)); a=ls.interpolate(max(dd-0.01,0)); b=ls.interpolate(min(dd+0.01,ls.length))
            v=np.array([b.x-a.x,b.y-a.y]); v/=np.linalg.norm(v); best=(t,v); break
    if best is None: print('door not in wall',pt); continue
    t,v=best; n=np.array([-v[1],v[0]]); c=np.array(pt)
    res=[]
    for s in (-1,1):
        names_=set()
        for f in (-0.5,0,0.5):
            q=c+v*f*w*0.98+n*s*(t/2+0.06)
            names_.add(sp(q))
        res.append(names_)
    ok=all(len(r)==1 for r in res)
    A=list(res[0])[0]; B=list(res[1])[0]
    print(('OK ' if ok else 'BAD'),k,pt and [round(x,2) for x in pt],w,res)
    G[A].add(B); G[B].add(A)
# open connections (zero walls) : kitchen-living same unit
for (pt,t,u) in LY.L:
    if t=='kitchen': G[f'kitchen{u}'].add(f'living{u}'); G[f'living{u}'].add(f'kitchen{u}')
for nm in list(G):
    if nm and nm.startswith('corridorP'): G[nm].add('core')
for nm in sorted(set(names.values())):
    seen={nm}; fr=[(nm,[nm])]; path=None
    while fr:
        x,p=fr.pop(0)
        if x=='core': path=p; break
        for y in G[x]:
            if y not in seen: seen.add(y); fr.append((y,p+[y]))
    print(nm, path if path else 'NO PATH')
