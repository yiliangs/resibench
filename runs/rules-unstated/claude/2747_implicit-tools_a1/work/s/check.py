from layout import *
import numpy as np
inner=OUT.buffer(-F,join_style=2)
wu=unary_union([wallgeom(x) for x in W])
free=inner.difference(wu).difference(COREU)
comps=list(free.geoms)
def comp_at(p):
    P=Point(p)
    for i,c in enumerate(comps):
        if c.distance(P)<1e-6: return i
    if any(cp.buffer(1e-6).contains(P) for _,cp in CORES): return 'core'
    return None
labmap={}
for l in LB:
    i=comp_at(l['at']); labmap[i]=(l.get('unit'),l['type'],l['at'])
G={}
def edge(a,b,why):
    G.setdefault(a,set()).add(b); G.setdefault(b,set()).add(a)
for dd in DR:
    p=np.array(dd['at'])
    # nearest wall
    best=None
    for x in W:
        ls=LineString(x['path']); dist=ls.distance(Point(p))
        if best is None or dist<best[0]: best=(dist,x,ls)
    dist,x,ls=best
    s=ls.project(Point(p)); a=np.array(ls.interpolate(max(s-0.01,0)).coords[0]); b=np.array(ls.interpolate(s+0.01).coords[0])
    t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]])
    off=max(x['thickness'],0.25)/2+0.08
    sides=[]
    for sg in (1,-1):
        cs=set()
        for al in (-dd['width']/2+0.03,0,dd['width']/2-0.03):
            cs.add(comp_at(p+sg*off*n+al*t))
        sides.append(cs)
    A=[labmap.get(c,c) for c in sides[0]]; B=[labmap.get(c,c) for c in sides[1]]
    ok=len(sides[0])==1 and len(sides[1])==1 and None not in sides[0]|sides[1]
    print('DOOR',dd['kind'],dd['at'],'d=%.3f'%dist,'OK' if ok else 'BAD',[a[:2] if isinstance(a,tuple) else a for a in A],[b[:2] if isinstance(b,tuple) else b for b in B])
    if ok: edge(list(sides[0])[0],list(sides[1])[0],'door')
# zero walls
for x in W:
    if x['thickness']==0:
        ls=LineString(x['path'])
        for s in np.linspace(0.1,ls.length-0.1,6):
            a=np.array(ls.interpolate(s-0.01).coords[0]); b=np.array(ls.interpolate(s+0.01).coords[0])
            t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]]); p=np.array(ls.interpolate(s).coords[0])
            c1=comp_at(p+0.03*n); c2=comp_at(p-0.03*n)
            if c1 is not None and c2 is not None and c1!=c2: edge(c1,c2,'open')
# reachability per unit
from collections import deque
seen={'core'}; q=deque(['core'])
while q:
    u=q.popleft()
    for v in G.get(u,()):
        if v in seen: continue
        if u!='core' and v!='core' and isinstance(u,int) and isinstance(v,int):
            if labmap.get(u,(None,))[0]!=labmap.get(v,(None,))[0]: print('CROSS-UNIT LINK',labmap.get(u),labmap.get(v))
        seen.add(v); q.append(v)
for i,(u,t,at) in labmap.items():
    if i not in seen: print('UNREACHABLE',u,t,at)
print('checked')
