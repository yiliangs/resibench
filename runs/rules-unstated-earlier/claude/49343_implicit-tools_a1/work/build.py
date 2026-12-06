import json, math
from inp import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
F=0.4
D=0.25; I=0.1
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def L(p,typ,u=None): labels.append((p,typ,u))
def Dr(p,w,k='room'): doors.append((p,w,k))
def half(m, x_core_w, x_core_e, uM, uE):
    X=(lambda x: x) if not m else (lambda x: 35-x)
    P=lambda pts:[(X(x),y) for x,y in pts]
    # end unit / core wall + landing
    W(P([(x_core_w,13.2),(x_core_w,9.3),(6.5,9.3),(6.5,3.5)]),D)
    W(P([(6.5,7.55),(x_core_e,7.55)]),D)
    W(P([(x_core_e,13.2),(x_core_e,7.55)]),D)
    W(P([(x_core_e,7.55),(x_core_e,4.7)]),0)
    # end unit
    W(P([(-0.3,9.3),(6.5,9.3)]),I)
    W(P([(3.9,9.3),(3.9,13.2)]),I)
    W(P([(-0.3,7.9),(6.5,7.9)]),I)
    W(P([(2.9,7.9),(2.9,9.3)]),I)
    W(P([(4.9,3.45),(4.9,7.9)]),0)
    L(P([(1.5,11.2)])[0],'bedroom',uE); L(P([(5.6,11.2)])[0],'bedroom',uE)
    L(P([(1.4,8.6)])[0],'bathroom',uE); L(P([(4.6,8.6)])[0],'corridor',uE)
    L(P([(2.2,6.2)])[0],'living',uE); L(P([(5.6,6.2)])[0],'kitchen',uE)
    L(P([(7.1,8.4)])[0],'corridor')
    Dr(P([(6.5,8.56)])[0],0.9,'entrance')
    Dr(P([(2.9,8.6)])[0],0.8); Dr(P([(3.4,9.3)])[0],0.8); Dr(P([(4.6,9.3)])[0],0.8); Dr(P([(4.0,7.9)])[0],0.9)
    # middle unit
    xc=X(17.5)
    W(P([(9.85,8.15),(17.5,8.15)]),I)
    W(P([(9.85,10.05),(17.5,10.05)]),I)
    W(P([(13.65,10.05),(13.65,13.2)]),I)
    W(P([(14.05,8.15),(14.05,4.7)]),I)
    W(P([(15.05,8.15),(15.05,10.05)]),I)
    L(P([(11.8,11.5)])[0],'bedroom',uM); L(P([(15.5,11.5)])[0],'bedroom',uM)
    L(P([(15.7,6.5)])[0],'bedroom',uM); L(P([(16.2,9.1)])[0],'bathroom',uM)
    L(P([(12.5,9.1)])[0],'corridor',uM); L(P([(12.0,6.5)])[0],'living',uM)
    L(P([(8.2,6.2)])[0],'kitchen',uM)
    Dr(P([(x_core_e,8.72)])[0],0.9,'entrance')
    Dr(P([(11.5,8.15)])[0],0.9); Dr(P([(10.6,10.05)])[0],0.8); Dr(P([(14.3,10.05)])[0],0.8)
    Dr(P([(14.55,8.15)])[0],0.8); Dr(P([(15.05,9.1)])[0],0.8)
half(False,7.48,9.85,0,2)
half(True,7.48,35-25.16,1,3)
# remove the mirrored-wrong core-east wall entries (handled explicitly above)
W([(17.5,13.2),(17.5,4.4)],D)

def build():
    out=Polygon([rot(p) for p in outline])
    inner=out.buffer(-F,join_style='mitre')
    cs=[Polygon([rot(p) for p in c]) for c in cores]
    free=inner
    for c in cs: free=free.difference(c)
    ws=[LineString(p).buffer(t/2,cap_style='flat',join_style='mitre') for p,t in walls if t>0]
    free=free.difference(unary_union(ws))
    zl=[LineString(p) for p,t in walls if t==0]
    polys=[q for q in polygonize(unary_union([free.boundary]+zl)) if free.contains(q.representative_point())]
    return polys
polys=build()
from collections import defaultdict
ua=defaultdict(float)
used=set()
for p,typ,u in labels:
    hit=[i for i,q in enumerate(polys) if q.contains(Point(p))]
    if not hit: print('LABEL MISS',p,typ,u); continue
    i=hit[0]
    if i in used: print('DUP',p,typ)
    used.add(i)
    a=polys[i].area
    b=polys[i].bounds
    print(f"{typ:10s} u={u} {a:6.2f}  {b[2]-b[0]:.2f}x{b[3]-b[1]:.2f}")
    if u is not None: ua[u]+=a
print(dict(ua))
for i,q in enumerate(polys):
    if i not in used and q.area>0.05: print('unlabelled',round(q.area,3),q.bounds)
# output
def R(p): x,y=unrot(p); return [round(x,2),round(y,2)]
res={"facade":F,"walls":[{"path":[R(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict(at=R(p),type=typ,**({"unit":u} if u is not None else {})) for p,typ,u in labels],
 "doors":[{"at":R(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(res,open('layout.json','w'))
names={}
for p,typ,u in labels:
    for i,q in enumerate(polys):
        if q.contains(Point(p)): names[i]=f"{typ}{'' if u is None else u}@{p[0]:.1f},{p[1]:.1f}"
def find(pt):
    for i,q in enumerate(polys):
        if q.contains(Point(pt)): return names.get(i,'UNLAB')
    return 'none'
for p,w,k in doors:
    for path,t in walls:
        if t==0: continue
        ls=LineString(path)
        if ls.distance(Point(p))<1e-6:
            # find segment
            for a,b in zip(path,path[1:]):
                if LineString([a,b]).distance(Point(p))<1e-6:
                    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); dx/=n; dy/=n
                    nx,ny=-dy,dx; o=t/2+0.05
                    s=[]
                    for f in (-w/2+0.02,0,w/2-0.02):
                        q=(p[0]+dx*f,p[1]+dy*f)
                        s.append((find((q[0]+nx*o,q[1]+ny*o)),find((q[0]-nx*o,q[1]-ny*o))))
                    print(k,p,w,s[1], 'OK' if len(set(s))==1 else s)
            break
    else: print('door not on wall',p)
