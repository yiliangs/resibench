import sys
exec(open(sys.argv[1] if len(sys.argv)>1 else 'design.py').read())
band=OUTL.difference(OUTL.buffer(-F,join_style=2))
wg=[LineString(pa).buffer(t/2,cap_style=2,join_style=2) for pa,t in walls if t>0]
solid=unary_union([band]+wg+CORESL)
free=OUTL.difference(solid)
zl=[LineString(pa) for pa,t in walls if t==0]
if zl: free=free.difference(unary_union([z.buffer(0.002,cap_style=2) for z in zl]))
polys=[q for q in (free.geoms if hasattr(free,'geoms') else [free]) if q.area>0.01]
rooms=[]
used=set()
for (pt,t,u) in labels:
    hit=[i for i,q in enumerate(polys) if q.contains(Point(pt))]
    if not hit: print('LABEL MISS',pt,t,u); continue
    i=hit[0]
    if i in used: print('DUP LABEL',pt,t,u)
    used.add(i); rooms.append((polys[i],t,u))
for i,q in enumerate(polys):
    if i not in used: print('UNLABELED',round(q.area,2),[round(v,2) for v in q.representative_point().coords[0]])
from collections import defaultdict
tot=defaultdict(float)
prog={pp['unit_index']:pp for pp in D['programme']}
for q,t,u in rooms:
    tot[u]+=q.area
for u in sorted(tot,key=lambda v:-1 if v is None else v):
    print('UNIT',u,round(tot[u],1),'target',prog[u]['net_area'] if u is not None else '-')
    for q,t,uu in rooms:
        if uu==u:
            b=q.bounds
            fac=q.buffer(0.05).intersection(band).area>0.01
            print('   %-9s %5.1f  bbox %.2f..%.2f x %.2f..%.2f %s'%(t,q.area,b[0],b[2],b[1],b[3],'F' if fac else ''))
# doors
for (pt,w,k) in doors:
    P_=Point(pt)
    inwall=[i for i,(pa,t) in enumerate(walls) if t>0 and LineString(pa).distance(P_)<0.01]
    if not inwall: print('DOOR NOT ON WALL',pt); continue
    pa,t=walls[inwall[0]]
    ls=LineString(pa)
    # direction
    d=ls.project(P_)
    a=ls.interpolate(max(d-0.01,0));b=ls.interpolate(min(d+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y;n=math.hypot(dx,dy);dx/=n;dy/=n
    side=[]
    for sg in (1,-1):
        q=Point(pt[0]+sg*(-dy)*(t/2+0.05),pt[1]+sg*dx*(t/2+0.05))
        r=[(tt,uu) for qq,tt,uu in rooms if qq.contains(q)]
        side.append(r[0] if r else None)
    # check opening fully within both rooms
    seg=LineString([(pt[0]-dx*w/2,pt[1]-dy*w/2),(pt[0]+dx*w/2,pt[1]+dy*w/2)])
    ok=True
    for sg in (1,-1):
        sh=shapely.affinity.translate(seg,sg*(-dy)*(t/2+0.03),sg*dx*(t/2+0.03))
        if not any(qq.buffer(0.001).contains(sh) for qq,tt,uu in rooms): ok=False
    print('door',k,pt,w,side,'' if ok else 'OPENING NOT CLEAR')
import shapely.affinity
cols={'living':(240,200,120),'kitchen':(240,140,100),'bedroom':(150,200,240),'bathroom':(120,220,200),'corridor':(220,220,220),'storeroom':(180,160,200),'dining':(240,220,160),'balcony':(200,240,200)}
layers=[(OUTL,(250,250,250))]
for q,t,u in rooms:
    col=cols[t] if u is not None else (255,255,150)
    layers.append((q,col))
layers.append((solid.difference(unary_union(CORESL)),(40,40,40)))
for cc in CORESL: layers.append((cc,(200,60,60)))
for pt,w,k in doors: layers.append((Point(pt).buffer(w/2),(0,160,0) if k=='room' else (0,0,255)))
for q,t,u in rooms:
    layers.append((q.representative_point().buffer(0.12*(1+(u or 0))) if False else Point(0,0).buffer(0.0001),(0,0,0)))
import base
base.OUT=OUTL
png('plan.png',layers,900)
