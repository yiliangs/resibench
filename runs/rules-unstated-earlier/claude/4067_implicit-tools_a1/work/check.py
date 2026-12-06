import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
L=json.load(open('layout.json'))
outl=Polygon(d['outline'])
inner=outl.buffer(-L['facade'],join_style=2)
obs=[]
lines=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: obs.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: obs.append(ls.buffer(0.002,cap_style=2))
for c in d['cores']: obs.append(Polygon(c['polygon']))
free=inner.difference(unary_union(obs))
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
units={}
used=set()
for lab in L['labels']:
    pt=Point(lab['at'])
    hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print('LABEL MISS',lab); continue
    i=hit[0]
    if i in used: print('DUP',lab)
    used.add(i)
    a=polys[i].area
    u=lab.get('unit','pub')
    units.setdefault(u,[]).append((lab['type'],round(a,1)))
for i,p in enumerate(polys):
    if i not in used and p.area>0.05: print('unlabelled',round(p.area,2),[round(v,2) for v in p.representative_point().coords[0]])
tg={p['unit_index']:p['net_area'] for p in d['programme']}
for u,rs in units.items():
    tot=sum(a for t,a in rs if t!='balcony')
    print(u,round(tot,1),tg.get(u),rs)
# doors: check each door point lies in a wall band
for dd in L['doors']:
    pt=Point(dd['at'])
    if not any(o.buffer(0.01).contains(pt) for o in obs): print('door not in wall',dd)
# door side check
import math
def room_at(pt):
    for i,p in enumerate(polys):
        if p.contains(pt): return i
    return None
labmap={}
for lab in L['labels']:
    i=room_at(Point(lab['at']))
    if i is not None: labmap[i]=(lab['type'],lab.get('unit','pub'))
for c in d['cores']:
    pass
edges=[]
for dd in L['doors']:
    pt=Point(dd['at']); best=None
    for w in L['walls']:
        if w['thickness']==0: continue
        pts=w['path']
        for a,b in zip(pts,pts[1:]):
            s=LineString([a,b]); dist=s.distance(pt)
            if best is None or dist<best[0]: best=(dist,a,b,w['thickness'])
    _,a,b,t=best
    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); dx/=n; dy/=n
    nx,ny=-dy,dx
    sides=[]
    for k in (-1,0,1):
        cx=dd['at'][0]+k*dd['width']/2*dx*0.98; cy=dd['at'][1]+k*dd['width']/2*dy*0.98
        r1=room_at(Point(cx+nx*(t/2+0.05),cy+ny*(t/2+0.05)))
        r2=room_at(Point(cx-nx*(t/2+0.05),cy-ny*(t/2+0.05)))
        sides.append((r1,r2))
    ok=len(set(sides))==1 and None not in sides[0]
    names=[labmap.get(r,('?',r)) for r in sides[1]]
    if not ok: print('DOOR BAD',dd,[[labmap.get(r,('?',r)) for r in s] for s in sides])
    else: edges.append((sides[1],dd['kind'],names))
print('doors ok', len(edges))
for e in edges: print(e[1],e[2])
