import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import DATA, to_global, to_local

out = json.load(open('/home/agent/work/layout.json'))
F = out['facade']
outline = Polygon(DATA['outline'])
cores = [Polygon(c['polygon']) for c in DATA['cores']]
fac = outline.difference(outline.buffer(-F))
wl = [(LineString(w['path']), w['thickness']) for w in out['walls'] if w['thickness'] > 0]
free = outline.difference(fac).difference(unary_union([l.buffer(t/2,cap_style=2,join_style=2) for l,t in wl])).difference(unary_union(cores))
spaces = list(free.geoms) if hasattr(free,'geoms') else [free]
def room_of(pt):
    for k,sp in enumerate(spaces):
        if sp.contains(Point(pt)): return k
    return None
lab_of = {}
for k,sp in enumerate(spaces):
    for lb in out['labels']:
        if sp.contains(Point(lb['at'])): lab_of[k]=(lb['type'],lb.get('unit')); break

adj = {k:set() for k in range(len(spaces))}
for d in out['doors']:
    c = d['at']; w=d['width']
    # find wall & normal
    best=None;bd=1e9
    for l,t in wl:
        dd=l.distance(Point(c))
        if dd<bd: bd=dd;best=(l,t)
    l,t=best
    pr=l.project(Point(c)); eps=0.05
    a=l.interpolate(max(0,pr-eps)); b=l.interpolate(min(l.length,pr+eps))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
    nx,ny=-dy,dx
    off=t/2+0.06
    p1=(c[0]+nx*off,c[1]+ny*off); p2=(c[0]-nx*off,c[1]-ny*off)
    r1,r2=room_of(p1),room_of(p2)
    if r1 is not None and r2 is not None and r1!=r2:
        adj[r1].add(r2); adj[r2].add(r1)
    else:
        print('DOOR not connecting:', d, '->', lab_of.get(r1), lab_of.get(r2))

# connectivity per unit
for un in range(4):
    ks=[k for k in lab_of if lab_of[k][1]==un]
    if not ks: continue
    seen={ks[0]}; stack=[ks[0]]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in ks and y not in seen: seen.add(y);stack.append(y)
    missing=[lab_of[k] for k in ks if k not in seen]
    print('unit',un,'rooms',len(ks),'connected',len(seen),'MISSING',missing)
    # entrance room
    for d in out['doors']:
        if d['kind']=='entrance':
            c=d['at']
            for k in ks:
                if spaces[k].distance(Point(c))<0.3:
                    print('   entrance near', lab_of[k])
