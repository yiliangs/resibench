import sys, json, math
exec(open('/tmp/geo.py').read())
exec(open('/home/agent/work/src/plan.py').read())
from shapely.geometry import MultiPolygon
inner=OUT.buffer(-F,join_style=2)
solids=[]; cuts=[]
for pts,t in W:
    ls=LineString(pts)
    if t>0: solids.append(ls.buffer(t/2,cap_style=2,join_style=2))
    else: cuts.append(ls.buffer(0.002,cap_style=2))
free=inner.difference(unary_union(solids+cuts+[c for _,c in CORES]))
regs=list(free.geoms) if hasattr(free,'geoms') else [free]
res={}
unl=0
used=set()
for r in regs:
    labs=[l for l in L if r.contains(Point(l[0],l[1]))]
    if len(labs)!=1:
        if r.area>0.05: print('REGION', round(r.area,2), r.centroid, 'labels', labs)
        unl+=r.area; continue
    l=labs[0]; used.add(l)
    res.setdefault(l[3],[]).append((l[2],r))
for l in L:
    if l not in used: print('label unused/in wall',l)
tot=0
for u in sorted(res,key=lambda x:(x is None, x)):
    s=0
    for t,r in res[u]:
        mrr=r.minimum_rotated_rectangle
        xs=[p for p in mrr.exterior.coords]
        a=math.dist(xs[0],xs[1]); b=math.dist(xs[1],xs[2])
        print(f'  u{u} {t:10s} {r.area:6.2f}  {min(a,b):.2f}x{max(a,b):.2f}')
        if t not in('balcony',) and u is not None: s+=r.area
        if u is None: tot+=r.area
    print('UNIT',u,round(s,2))
print('public',round(tot,2),'unlabeled',round(unl,2))
