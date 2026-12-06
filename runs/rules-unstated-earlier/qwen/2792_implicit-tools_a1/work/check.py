from build import *
from shapely.ops import unary_union
from shapely.geometry import LineString, Point
import math

inner = outline_real.buffer(-FAC, join_style=2)
bands=[]; wallinfo=[]
for p,th in walls_g:
    if th<=0: continue
    lr=LineString([g2r(s,t) for s,t in p])
    bands.append(lr.buffer(th/2, cap_style=2, join_style=2))
    wallinfo.append((p,th,lr))
core_real=[Polygon([g2r(s,t) for s,t in c.exterior.coords]) for c in cores_g]
free=inner.difference(unary_union(bands+core_real))
polys=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>=0.05]

def comp_at(pt):
    for i,pp in enumerate(polys):
        if pp.contains(pt): return i
    return None

def label_of(i):
    for s,t,ty,u in labels_g:
        if polys[i].contains(Point(g2r(s,t))): return (ty,u)
    return None

# door connectivity
edges={i:set() for i in range(len(polys))}
bad=[]
for s,t,w,k in doors_g:
    pt=Point(g2r(s,t))
    # find wall whose centreline near point
    best=None;bd=1e9
    for p,th,lr in wallinfo:
        d=lr.distance(pt)
        if d<th/2+0.06 and d<bd:
            bd=d;best=(p,th,lr)
    if best is None:
        bad.append(('no wall',s,t,k)); continue
    p,th,lr=best
    # direction: find nearest segment in grid
    # locate segment
    seg=None;sd=1e9
    for i in range(len(p)-1):
        ls=LineString([p[i],p[i+1]])
        d=ls.distance(Point(s,t))
        if d<sd: sd=d;seg=(p[i],p[i+1])
    (s1,t1),(s2,t2)=seg
    dx,dy=s2-s1,t2-t1; L=math.hypot(dx,dy); dx,dy=dx/L,dy/L
    nx,ny=-dy,dx  # perpendicular in grid
    off=th/2/1.0128+0.08
    a=Point(g2r(s+nx*off,t+ny*off)); b=Point(g2r(s-nx*off,t-ny*off))
    ca,cb=comp_at(a),comp_at(b)
    if ca is None or cb is None or ca==cb:
        bad.append(('door not between 2 rooms',s,t,k,ca,cb)); continue
    edges[ca].add(cb); edges[cb].add(ca)

print('bad doors:',bad)
# BFS per unit from entrance
from collections import deque
for u in range(4):
    # entrance door component (unit side)
    start=None
    for s,t,w,k in doors_g:
        if k!='entrance': continue
        # find unit-side comp: the one whose label unit==u
        pt=Point(g2r(s,t))
        for p,th,lr in wallinfo:
            if lr.distance(pt)<th/2+0.06:
                seg=None;sd=1e9
                for i in range(len(p)-1):
                    ls=LineString([p[i],p[i+1]]); d=ls.distance(Point(s,t))
                    if d<sd: sd=d;seg=(p[i],p[i+1])
                (s1,t1),(s2,t2)=seg; dx,dy=s2-s1,t2-t1;L=math.hypot(dx,dy);dx,dy=dx/L,dy/L;nx,ny=-dy,dx;off=th/2/1.0128+0.08
                for sign in (1,-1):
                    c=comp_at(Point(g2r(s+nx*off*sign,t+ny*off*sign)))
                    if c is not None and label_of(c) and label_of(c)[1]==u:
                        start=c
    rooms=[i for i in range(len(polys)) if label_of(i) and label_of(i)[1]==u]
    seen=set();dq=deque([start]) if start is not None else deque()
    while dq:
        x=dq.popleft()
        if x in seen: continue
        seen.add(x)
        for y in edges[x]:
            if y not in seen: dq.append(y)
    missing=[label_of(i) for i in rooms if i not in seen]
    print('unit',u,'entrance start',label_of(start) if start is not None else None,'unreachable rooms:',missing)
