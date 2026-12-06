import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
out = json.load(open('/home/agent/work/layout.json'))
outline = data['outline']; cores=data['cores']
theta=math.atan2(1.39,11.92); c,s=math.cos(theta),math.sin(theta)
def to_local(p):
    x,y=p[0]-6.32,p[1]; return (x*c+y*s,-x*s+y*c)

# thickness limits
assert out['facade']<=0.45
for w in out['walls']: assert w['thickness']<=0.45, w
# decimals
for w in out['walls']:
    for p in w['path']:
        assert round(p[0],2)==p[0] and round(p[1],2)==p[1]
print("thickness/decimals OK")

# door on wall check (local)
walls_loc=[(LineString([to_local(p) for p in w['path']]), w['thickness']) for w in out['walls']]
for d in out['doors']:
    pt=Point(to_local(d['at']))
    ok=any(ls.distance(pt)<0.06 for ls,t in walls_loc)
    if not ok: print("DOOR NOT ON WALL:", d)
print("door-on-wall check done")

# connectivity: rooms as components (closed walls), doors link components
loc_outline=Polygon([to_local(p) for p in outline])
interior=loc_outline.buffer(-out['facade'])
wu=unary_union([ls.buffer(t/2,cap_style=2,join_style=2) if t>0 else ls for ls,t in walls_loc])
cu=unary_union([Polygon([to_local(p) for p in co['polygon']]) for co in cores])
free=interior.difference(wu).difference(cu)
polys=list(free.geoms)
def comp(pt):
    for i,p in enumerate(polys):
        if p.contains(pt): return i
    return None
labels=[]
for l in out['labels']:
    i=comp(Point(to_local(l['at'])))
    labels.append((l.get('unit'),l['type'],i))
# door links: a door connects the two components on either side of the wall
import collections
adj=collections.defaultdict(set)
for d in out['doors']:
    u,v=to_local(d['at'])
    # find wall direction
    best=None;bd=1e9
    for ls,t in walls_loc:
        dd=ls.distance(Point(u,v))
        if dd<bd: bd=dd;best=ls
    # sample perpendicular offsets
    coords=list(best.coords)
    # find nearest segment
    pt=Point(u,v); proj=best.interpolate(best.project(pt))
    # tangent
    eps=0.01
    p1=best.interpolate(max(0,best.project(pt)-eps)); p2=best.interpolate(min(best.length,best.project(pt)+eps))
    tx,ty=p2.x-p1.x,p2.y-p1.y; n=math.hypot(tx,ty)
    nx,ny=-ty/n,tx/n
    off=0.3
    a=comp(Point(u+nx*off,v+ny*off)); b=comp(Point(u-nx*off,v-ny*off))
    if a is not None and b is not None:
        adj[a].add(b); adj[b].add(a)
    else:
        print("door sides missing", d, a, b)
# public corridor component
pub=[i for u,t,i in labels if u is None]
# BFS from public
seen=set(pub); stack=list(pub)
while stack:
    x=stack.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); stack.append(y)
for u,t,i in labels:
    if i is None: print("LABEL NO COMP",u,t); continue
    if i not in seen: print("NOT REACHABLE from public:",u,t,i)
print("connectivity check done; comps",len(polys),"reachable",len(seen))
