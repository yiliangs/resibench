import sys, json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
import importlib
sys.argv=['plan']+sys.argv[1:]
import plan as PL
from build import *
band=OUTL.difference(OUTL.buffer(-F,join_style=2))
wg=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in PL.walls if t>0]
cores=[]
for co in D['cores']:
    cores.append(Polygon([toL(p) for p in co['polygon']]))
solid=unary_union([band]+wg+cores)
free=OUTL.difference(solid)
# zero walls split
zl=[LineString(p) for p,t in PL.walls if t==0]
from shapely.ops import split
regs=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for z in zl:
    nr=[]
    for r in regs:
        try: nr+=list(split(r,z.buffer(0.001)).geoms) if False else list(split(r,z).geoms)
        except Exception: nr.append(r)
    regs=nr
used=set(); tot={}; bal={}; cov=0
for (p,t,u) in PL.labels:
    hit=[i for i,r in enumerate(regs) if r.contains(Point(p))]
    if not hit: print('LABEL MISS',p,t,u); continue
    i=hit[0]
    if i in used: print('DUP region',p,t,u)
    used.add(i); a=regs[i].area; cov+=a
    print(f'{str(u):5}{t:10}{a:6.1f}  {p}')
    if u is not None:
        if t=='balcony': bal[u]=bal.get(u,0)+a
        else: tot[u]=tot.get(u,0)+a
for i,r in enumerate(regs):
    if i not in used and r.area>0.05: print('UNLABELED',round(r.area,2),r.representative_point())
for u in sorted(tot): print('unit',u,round(tot[u],1),'bal',round(bal.get(u,0),1),'target',D['programme'][u]['net_area'])
coverage=(OUTL.area-sum(r.area for i,r in enumerate(regs) if i not in used))/OUTL.area
print('coverage',coverage)
# doors check: door point inside some wall
for p,w,k in PL.doors:
    if not any(g.buffer(0.01).contains(Point(p)) for g in wg) and not any(LineString(q).distance(Point(p))<0.02 for q,t in PL.walls if t==0):
        print('door not in wall',p)
