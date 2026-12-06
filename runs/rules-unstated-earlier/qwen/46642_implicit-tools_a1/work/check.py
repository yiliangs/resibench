import build as B
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import math

polys = B.build_regions()
def reg(pt):
    for i,p in enumerate(polys):
        if p.contains(Point(pt)): return i
    return None

# label region map
labreg={}
for (x,y,ty,u) in B.LABELS:
    labreg[(x,y)]=(reg((x,y)),ty,u)

# wall segments lookup
segs=[]
for path,t in B.WALLS:
    for a,b in zip(path[:-1],path[1:]):
        segs.append((a,b,t))

def wall_at(x,y):
    best=None;bd=1e9
    for a,b,t in segs:
        ls=LineString([a,b]);d=ls.distance(Point(x,y))
        if d<bd:bd=d;best=(a,b,t)
    return best,bd

print('--- door checks ---')
adj=set()
for (x,y,w,k) in B.DOORS:
    (a,b,t),d=wall_at(x,y)
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy);ux,uy=dx/L,dy/L
    px,py=-uy,ux;off=t/2+0.06
    r1=reg((x+px*off,y+py*off));r2=reg((x-px*off,y-py*off))
    t1=labreg.get((x,y))
    info1=[(ty,u) for (xx,yy),(i,ty,u) in labreg.items() if i==r1]
    info2=[(ty,u) for (xx,yy),(i,ty,u) in labreg.items() if i==r2]
    ok = r1 is not None and r2 is not None and r1!=r2
    if r1 is not None and r2 is not None: adj.add((min(r1,r2),max(r1,r2)))
    flag='' if ok else '  <<< BAD'
    if k=='entrance':
        us={u for _,u in info1+info2}
        if None not in us: flag+='  <<< entrance not on corridor'
    print(f'{k:8s} ({x},{y}) w={w} dist={d:.3f} {info1} | {info2}{flag}')

# open (zero-thickness) adjacency
for path,t in B.WALLS:
    if t==0:
        ls=LineString(path)
        # sample along line, find regions on both sides
        for f in (0.25,0.5,0.75):
            pt=ls.interpolate(f,normalized=True)
            a,b=path[0],path[-1];dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
            px,py=-dy/L,dx/L;off=0.05
            r1=reg((pt.x+px*off,pt.y+py*off));r2=reg((pt.x-px*off,pt.y-py*off))
            if r1 is not None and r2 is not None and r1!=r2:
                adj.add((min(r1,r2),max(r1,r2)))

# connectivity from public corridor
corr=[i for (xx,yy),(i,ty,u) in labreg.items() if u is None]
import collections
g=collections.defaultdict(set)
for a,b in adj:g[a].add(b);g[b].add(a)
seen=set(corr);stack=list(corr)
while stack:
    n=stack.pop()
    for m in g[n]:
        if m not in seen:seen.add(m);stack.append(m)
print('--- unreachable labelled spaces ---')
for (xx,yy),(i,ty,u) in labreg.items():
    if i not in seen:print('UNREACHABLE',ty,u,(xx,yy))

# corridor touches stair?
stair=B.CORES[0]
corrpoly=unary_union([polys[i] for i in corr])
print('corridor touches staircase:', corrpoly.distance(stair)<0.05, 'dist',round(corrpoly.distance(stair),3))
print('corridor area', round(corrpoly.area,2))

# unit-core contact without wall: check each unit region boundary vs cores
print('--- core adjacency (unit regions touching core) ---')
for (xx,yy),(i,ty,u) in labreg.items():
    if u is None:continue
    for c in B.CORES:
        if polys[i].distance(c)<0.02:
            print('unit',u,ty,'touches core at',polys[i].representative_point().coords[0])
