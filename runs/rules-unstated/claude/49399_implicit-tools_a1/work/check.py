import json,math
from geo import *
from shapely.geometry import Point, LineString
lay=json.load(open('layout.json'))
out,inner,W,cores,rooms=build(lay,False)
named=[(p,l[0]) for p,l in rooms if l]
def room_at(pt):
    for i,(p,l) in enumerate(named):
        if p.buffer(0.02).contains(Point(pt)): return i
    return None
def nm(i):
    if i is None: return 'NONE'
    l=named[i][1]; return f"{l['type']}{l.get('unit','P')}"
adj={i:set() for i in range(len(named))}
for d in lay['doors']:
    pt=Point(d['at']); best=None
    for w in lay['walls']:
        ls=LineString(w['path']); dd=ls.distance(pt)
        if dd<=w['thickness']/2+1e-3 and (best is None or dd<best[0]): best=(dd,w,ls)
    if best is None:
        # facade?
        print('door not in wall',d); continue
    _,w,ls=best
    # segment direction
    pr=ls.project(pt); a=ls.interpolate(max(pr-0.05,0)); b=ls.interpolate(min(pr+0.05,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=w['thickness']/2+0.08
    q=ls.interpolate(pr)
    r1=room_at((q.x+nx*off,q.y+ny*off)); r2=room_at((q.x-nx*off,q.y-ny*off))
    # check door width fits
    for s in (-1,1):
        e=ls.interpolate(pr+s*d['width']/2)
        e1=room_at((e.x+nx*off,e.y+ny*off)); e2=room_at((e.x-nx*off,e.y-ny*off))
        if e1!=r1 or e2!=r2: print('  door edge leaves room',d['at'],nm(r1),nm(r2),'->',nm(e1),nm(e2))
    print(d['kind'],nm(r1),'<->',nm(r2))
    if r1 is not None and r2 is not None: adj[r1].add(r2); adj[r2].add(r1)
# open (zero) walls connect too
for w in lay['walls']:
    if w['thickness']==0:
        ls=LineString(w['path'])
        for k in range(1,20):
            q=ls.interpolate(k/20,normalized=True)
            a=ls.interpolate(max(ls.project(q)-0.05,0)); b=ls.interpolate(min(ls.project(q)+0.05,ls.length))
            dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
            r1=room_at((q.x+nx*0.05,q.y+ny*0.05)); r2=room_at((q.x-nx*0.05,q.y-ny*0.05))
            if r1 is not None and r2 is not None and r1!=r2: adj[r1].add(r2); adj[r2].add(r1)
# reachability from public
pub=[i for i,(p,l) in enumerate(named) if 'unit' not in l]
seen=set(pub); st=list(pub)
while st:
    i=st.pop()
    for j in adj[i]:
        if j not in seen: seen.add(j); st.append(j)
for i,(p,l) in enumerate(named):
    if i not in seen: print('UNREACHABLE',nm(i))
# core touching
for i,(p,l) in enumerate(named):
    if 'unit' in l:
        for c in cores:
            if p.distance(c)<0.02: print('TOUCH CORE',nm(i),p.distance(c))
# windows: habitable touching facade band
fb=out.difference(inner)
for i,(p,l) in enumerate(named):
    L=p.buffer(0.02).intersection(fb.buffer(0.01)).length if False else p.buffer(0.03).intersection(fb).area/0.03
    if l['type'] in('living','bedroom','kitchen','balcony'): print('facade contact',nm(i),round(L,2))
# unit contacts across units
for i,(p,l) in enumerate(named):
    for j,(q,m) in enumerate(named):
        if j>i and l.get('unit')!=m.get('unit') and p.distance(q)<0.1: print('NEAR other unit',nm(i),nm(j),round(p.distance(q),3))
