import json, math, sys, importlib
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import *
import layout as Lm
from render import png
F=0.38
inner=outline.buffer(-F,join_style='mitre')
band=outline.difference(inner)
coreu=unary_union([p for t,p in cores])
wb=[]; zb=[]
for pts,t in Lm.walls:
    ls=LineString(pts)
    if t>0: wb.append(ls.buffer(t/2,cap_style='flat',join_style='mitre'))
    else: zb.append(ls.buffer(0.003,cap_style='flat'))
wallu=unary_union(wb)
free=inner.difference(wallu).difference(coreu).difference(unary_union(zb) if zb else Polygon())
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
spaces=[]
for pg in polys:
    labs=[l for l in Lm.labels if pg.contains(Point(l[0]))]
    spaces.append((pg,labs))
from collections import defaultdict
ua=defaultdict(float); unl=0
for pg,labs in spaces:
    if len(labs)!=1:
        if pg.area>0.05: print('space area %.2f labels %s at %s'%(pg.area,labs,[round(v,1) for v in pg.representative_point().coords[0]]))
        if not labs: unl+=pg.area
        continue
    (pt,typ,u)=labs[0]
    print('%-10s u=%s %6.2f  bbox %s'%(typ,u,pg.area,[round(v,2) for v in pg.bounds]))
    if typ!='balcony' and u is not None: ua[u]+=pg.area
for l in Lm.labels:
    if not any(pg.contains(Point(l[0])) for pg in polys): print('LABEL IN WALL/CORE',l)
prog={p['unit_index']:p['net_area'] for p in d['programme']}
for u in sorted(ua): print('unit',u,'%.1f target %d (%+.1f%%)'%(ua[u],prog[u],100*(ua[u]/prog[u]-1)))
print('unlabeled %.2f'%unl)
# doors
def space_at(p):
    for i,(pg,labs) in enumerate(spaces):
        if pg.contains(Point(p)): return i
    return None
adj=defaultdict(set)
for (pt,wd,kind) in Lm.doors:
    best=None
    for pts,t in Lm.walls:
        if t==0: continue
        for a,b in zip(pts,pts[1:]):
            ls=LineString([a,b]); dd=ls.distance(Point(pt))
            if dd<1e-6 and (best is None): best=(a,b,t)
    if best is None: print('DOOR NOT ON WALL',pt); continue
    a,b,t=best; dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    ok=True
    for s in (-wd/2+0.02,0,wd/2-0.02):
        px,py=pt[0]+dx/n*s,pt[1]+dy/n*s
        s1=space_at((px+nx*(t/2+0.05),py+ny*(t/2+0.05))); s2=space_at((px-nx*(t/2+0.05),py-ny*(t/2+0.05)))
        if s1 is None or s2 is None or len(spaces[s1][1])!=1 or len(spaces[s2][1])!=1: ok=False
    if not ok: print('DOOR BAD',pt,wd,kind); continue
    adj[s1].add(s2); adj[s2].add(s1)
# zero-thickness adjacency
for i in range(len(spaces)):
    for j in range(i+1,len(spaces)):
        if spaces[i][0].distance(spaces[j][0])<0.01 and spaces[i][0].buffer(0.01).intersection(spaces[j][0].buffer(0.01)).area>0.01:
            # touching across zero line only
            adj[i].add(j); adj[j].add(i)
# reachability from public corridors
pub=[i for i,(pg,l) in enumerate(spaces) if len(l)==1 and l[0][2] is None]
seen=set(pub); st=list(pub)
while st:
    i=st.pop()
    for j in adj[i]:
        if j not in seen: seen.add(j); st.append(j)
for i,(pg,l) in enumerate(spaces):
    if len(l)==1 and i not in seen: print('UNREACHABLE',l)
# render
cols={'living':(250,200,120),'kitchen':(240,150,150),'dining':(250,220,170),'bedroom':(150,200,250),'bathroom':(150,240,230),'corridor':(220,220,220),'storeroom':(200,180,140),'balcony':(180,240,150)}
layers=[(band,(0,0,0)),(wallu,(60,60,60)),(coreu,(255,0,0))]
for pg,labs in spaces:
    if len(labs)==1:
        c=cols[labs[0][1]]
        if labs[0][2] is None: c=(255,255,120)
        layers.append((pg,c))
for (pt,wd,kind) in Lm.doors: layers.append((Point(pt).buffer(wd/2),(0,160,0) if kind=='room' else (200,0,200)))
for l in Lm.labels: layers.append((Point(l[0]).buffer(0.12),(0,0,0)))
png('plan.png',layers,(-1,-15.2,59.6,3.5),scale=int(sys.argv[1]) if len(sys.argv)>1 else 25)
print('--- core contacts')
for pg,labs in spaces:
    if len(labs)!=1: continue
    for t,cp in cores:
        if pg.distance(cp)<0.02:
            print('%-10s u=%s touches %s len %.2f'%(labs[0][1],labs[0][2],t,pg.buffer(0.03).intersection(cp.exterior).length))
