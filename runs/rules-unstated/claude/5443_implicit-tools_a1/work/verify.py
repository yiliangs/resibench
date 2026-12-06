import json,math,collections
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,split
from data import D, toL
L=json.load(open('layout.json'))
P=Polygon(D['outline']); F=L['facade']
band=P.difference(P.buffer(-F,join_style=2))
cores=[Polygon(k['polygon']) for k in D['cores']]
wb=[]
for w in L['walls']:
    if w['thickness']>0: wb.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
WU=unary_union(wb)
print('wall/core overlap', round(WU.intersection(unary_union(cores)).area,4))
free=P.difference(unary_union([WU,band]+cores))
pieces=list(free.geoms)
for w in L['walls']:
    if w['thickness']==0:
        z=LineString(w['path']); new=[]
        for pc in pieces: new+=list(split(pc,z).geoms)
        pieces=new
lab={}
for i,l in enumerate(L['labels']):
    h=[j for j,pc in enumerate(pieces) if pc.contains(Point(l['at']))]
    if len(h)!=1: print('BAD LABEL',l); continue
    if h[0] in lab: print('DUP',l)
    lab[h[0]]=(l['type'],l.get('unit'))
areas=collections.defaultdict(float)
for j,(t,u) in lab.items(): areas[u]+=pieces[j].area
cov=(sum(pieces[j].area for j in lab)+unary_union([WU,band]+cores).intersection(P).area)/P.area
print('coverage',round(cov,4)); print({k:round(v,1) for k,v in areas.items()})
print('unlabelled',[round(pc.area,2) for j,pc in enumerate(pieces) if j not in lab and pc.area>0.01])
# doors
def space_at(pt):
    for j,pc in enumerate(pieces):
        if pc.distance(Point(pt))<1e-6 and pc.contains(Point(pt)): return j
    for c,k in enumerate(cores):
        if k.contains(Point(pt)): return 'core%d'%c
    return None
G=collections.defaultdict(set)
for d in L['doors']:
    p=Point(d['at']); best=None
    for w in L['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path']); dist=ls.distance(p)
        if best is None or dist<best[0]: best=(dist,w,ls)
    dist,w,ls=best
    # local direction
    s=ls.project(p); a=ls.interpolate(max(s-0.05,0)); b=ls.interpolate(min(s+0.05,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=w['thickness']/2+0.08
    sides=[]
    for sg in (1,-1):
        for along in (0,-d['width']/2+0.05,d['width']/2-0.05):
            q=(p.x+sg*off*nx+along*dx/n,p.y+sg*off*ny+along*dy/n)
            sp=space_at(q)
            sides.append((sg,sp))
    A=set(sp for sg,sp in sides if sg==1); B=set(sp for sg,sp in sides if sg==-1)
    if len(A)!=1 or len(B)!=1 or None in A|B: print('DOOR PROBLEM',toL(d['at']),d,A,B,'dist',round(dist,3)); continue
    a=A.pop(); b=B.pop()
    na=lab.get(a,(a,None)) if not isinstance(a,str) else (a,'pub'); nb=lab.get(b,(b,None)) if not isinstance(b,str) else (b,'pub')
    G[a].add(b); G[b].add(a)
    if d['kind']=='entrance':
        ok = (na[1] is None or na[1]=='pub') != (nb[1] is None or nb[1]=='pub')
        if not ok: print('ENTRANCE wrong',d,na,nb)
    else:
        if na[1]!=nb[1] or na[1] is None: print('ROOM door wrong',d,na,nb)
for i in lab:
    for j in lab:
        if i<j and lab[i][1]==lab[j][1] and lab[i][1] is not None:
            inter=pieces[i].buffer(0.01).intersection(pieces[j].buffer(0.01))
            if inter.area>0.005: G[i].add(j); G[j].add(i)
# reachability per unit from public
pub=[j for j,(t,u) in lab.items() if u is None]+['core0','core1','core2']
seen=set(pub); st=list(pub)
# edges from public only via entrance; units internal
while st:
    x=st.pop()
    for y in G[x]:
        if y not in seen: seen.add(y); st.append(y)
for j,(t,u) in lab.items():
    if j not in seen: print('UNREACHABLE',t,u,round(pieces[j].area,1))
# openings via zero walls count: room open to another counts reachable
