import json,sys,math
from conv import *
from gen import make,P
for a in sys.argv[1:]:
    k,v=a.split('='); P[k]=float(v)
L=make(P)
res,unl,faces=build(L)
fl=[(lb,fc) for lb,fc in res if fc is not None]
def which(pt):
    p=Point(pt)
    for i,(lb,fc) in enumerate(fl):
        if fc.contains(p): return i
    return None
def nm(i): 
    if i is None: return 'NONE'
    lb=fl[i][0]; return f"{lb.get('unit','P')}:{lb['type']}@{lb['at']}"
edges=[]
for d in L['doors']:
    x,y=d['at']; best=None
    for w in L['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path'])
        dd=ls.distance(Point(x,y))
        if dd<1e-6:
            # direction of segment
            pts=w['path']
            for a,b in zip(pts,pts[1:]):
                if LineString([a,b]).distance(Point(x,y))<1e-6:
                    best=(w,a,b)
    if best is None: print('DOOR NOT ON WALL',d); continue
    w,a,b=best; t=w['thickness']
    dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy); dx/=l; dy/=l
    nx_,ny_=-dy,dx
    off=t/2+0.05
    sides=[]
    for s in (1,-1):
        ids=set()
        for k in (-0.5,0,0.5):
            px=x+dx*k*d['width']+s*nx_*off; py=y+dy*k*d['width']+s*ny_*off
            ids.add(which((px,py)))
        sides.append(ids)
    ok=all(len(si)==1 and None not in si for si in sides)
    A=list(sides[0])[0]; B=list(sides[1])[0]
    tag='' if ok else '  <-- PROBLEM '+str([[nm(i) for i in si] for si in sides])
    print(d['kind'],d['at'],nm(A),'<->',nm(B),tag)
    if ok: edges.append((A,B,d['kind']))
# zero-thickness adjacency
for i,(la,fa) in enumerate(fl):
    for j,(lb,fb) in enumerate(fl):
        if i<j and la.get('unit')==lb.get('unit') and la.get('unit') is not None:
            inter=fa.intersection(fb)
            if inter.length>0.5: edges.append((i,j,'open'))
# reachability
pub=[i for i,(lb,fc) in enumerate(fl) if 'unit' not in lb]
adj={i:set() for i in range(len(fl))}
for a,b,k in edges: adj[a].add(b); adj[b].add(a)
seen=set(pub); st=list(pub)
while st:
    c=st.pop()
    for n in adj[c]:
        if n not in seen: seen.add(n); st.append(n)
for i in range(len(fl)):
    if i not in seen: print('UNREACHABLE',nm(i))
# entrance per unit
for u in range(6):
    n=[e for e in edges if e[2]=='entrance' and (fl[e[0]][0].get('unit')==u or fl[e[1]][0].get('unit')==u)]
    print('unit',u,'entrances',len(n))
# rooms reachable without passing through other unit (check cross unit doors)
for a,b,k in edges:
    ua=fl[a][0].get('unit'); ub=fl[b][0].get('unit')
    if ua!=ub and k!='entrance': print('CROSS',nm(a),nm(b),k)
    if k=='entrance' and not (ua is None or ub is None): print('BAD ENTRANCE',nm(a),nm(b))
print('unlabeled',[round(f.area,2) for f in unl])
