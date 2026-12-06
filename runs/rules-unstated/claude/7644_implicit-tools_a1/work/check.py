import sys, json
from lib import *
import layout as LY
walls=[]
for path,t in LY.W:
    for seg in clipw(path):
        walls.append((seg,t))
wpolys=[LineString(p).buffer(max(t,0.004)/2,cap_style=2,join_style=2) for p,t in walls]
solid=unary_union(wpolys+CORES)
free=INN.difference(solid)
spaces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
res={}; used=set()
for (pt,t,u) in LY.L:
    P=Point(pt); hit=[i for i,g in enumerate(spaces) if g.contains(P)]
    if not hit: print('LABEL MISS',pt,t,u); continue
    hit=hit[0]
    if hit in used: print('DUP',pt,t,u)
    used.add(hit)
    res.setdefault(u,[]).append((t,round(spaces[hit].area,1)))
un=0
for i,g in enumerate(spaces):
    if i not in used:
        un+=g.area
        if g.area>0.05: print('unlabelled', round(g.area,2), [round(v,2) for v in g.representative_point().coords[0]])
tot=0
for u in sorted(res,key=lambda x:(x is None, x if x is not None else 0)):
    s=sum(a for t,a in res[u]); tot+=s
    tgt=d['programme'][u]['net_area'] if u is not None else 0
    print(u, round(s,1), tgt, f'{(s/tgt-1)*100 if tgt else 0:+.1f}%', res[u])
print('total',round(tot,1),'unlabelled',round(un,2),'coverage',round(1-un/OL.area,4))
