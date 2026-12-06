import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, polygonize
data=json.load(open('/home/agent/work/input.json'))
dx,dy=29.04-23.76,32.26-39.76; L=math.hypot(dx,dy); u=(dx/L,dy/L); n=(-u[1],u[0])
def fwd(p): return (u[0]*p[0]+u[1]*p[1], n[0]*p[0]+n[1]*p[1])
out=Polygon([fwd(p) for p in data['outline']]); inner=out.buffer(-0.3,join_style=2)
lay=json.load(open('/home/agent/work/layout.json'))
segs=[]; rw=[]; zl=[]
for w in lay['walls']:
    pts=[fwd(p) for p in w['path']]
    if w['thickness']==0:
        zl.append(LineString(pts)); continue
    rw.append(LineString(pts).buffer(w['thickness']/2,cap_style=2,join_style=2))
    for a,b in zip(pts[:-1],pts[1:]): segs.append((a,b,w['thickness']))
cores=[]
for c in data['cores']:
    p=c['polygon']
    g=Polygon([fwd(q) for q in p['exterior']],[[fwd(q) for q in h] for h in p.get('holes',[])]) if isinstance(p,dict) else Polygon([fwd(q) for q in p])
    cores.append(g)
solid=unary_union(rw+[out.difference(inner),unary_union(cores)])
free=inner.difference(solid)
rooms=[g for g in polygonize(unary_union([free.boundary]+zl)) if g.area>0.3 and free.contains(g.representative_point())]
def cid(p):
    for i,g in enumerate(rooms):
        if g.contains(Point(p)): return i
    return None
# label -> component
labcomp={}
for lb in lay['labels']:
    labcomp.setdefault(cid(fwd(lb['at'])), []).append((lb['type'],lb.get('unit')))
# door adjacency: sample both sides along nearest wall normal
def nearest_seg(p):
    best=None; bd=1e9
    for a,b,th in segs:
        ls=LineString([a,b]); d=ls.distance(Point(p))
        if d<bd: bd=d; best=(a,b,th)
    return best
edges=set()
door_issues=[]
for dr in lay['doors']:
    p=fwd(dr['at']); a,b,th=nearest_seg(p)
    vx,vy=b[0]-a[0],b[1]-a[1]; ln=math.hypot(vx,vy); nx,ny=-vy/ln,vx/ln
    off=th/2+0.15
    c1=cid((p[0]+nx*off,p[1]+ny*off)); c2=cid((p[0]-nx*off,p[1]-ny*off))
    if c1 is None or c2 is None or c1==c2:
        door_issues.append((dr['kind'],dr['at'],c1,c2))
    else:
        edges.add((min(c1,c2),max(c1,c2)))
# open-plan adjacency across zero-thickness walls
for ln in zl:
    a,b=ln.coords[0],ln.coords[-1]
    mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
    vx,vy=b[0]-a[0],b[1]-a[1]; ll=math.hypot(vx,vy); nx,ny=-vy/ll,vx/ll
    c1=cid((mx+nx*0.2,my+ny*0.2)); c2=cid((mx-nx*0.2,my-ny*0.2))
    if c1 is not None and c2 is not None and c1!=c2: edges.add((min(c1,c2),max(c1,c2)))
# build graph
from collections import defaultdict, deque
adj=defaultdict(set)
for a,b in edges: adj[a].add(b); adj[b].add(a)
# public corridor components
pub=set(i for i,l in labcomp.items() if any(t=='corridor' and un is None for t,un in l))
# check public corridor connected
if pub:
    start=next(iter(pub)); seen={start}; q=deque([start])
    while q:
        x=q.popleft()
        for y in adj[x]:
            if y not in seen: seen.add(y); q.append(y)
    print('public corridor components:',len(pub),'connected via doors:',len(pub&seen),'/',len(pub))
# per unit reachability from entrance
for un in range(6):
    comps=[i for i,l in labcomp.items() if any(un==u for t,u in l)]
    # entrance door connects unit hall to public; find unit hall comp
    hall=[i for i in comps if any(t=='corridor' and u==un for t,u in labcomp[i])]
    if not hall: print('unit',un,'NO HALL'); continue
    h=hall[0]; seen={h}; q=deque([h])
    while q:
        x=q.popleft()
        for y in adj[x]:
            if y not in seen: seen.add(y); q.append(y)
    missing=[i for i in comps if i not in seen]
    types=[labcomp[i] for i in missing]
    print('unit',un,'rooms',len(comps),'unreachable',len(missing), types if missing else '')
print('door issues (kind,at,c1,c2):')
for x in door_issues: print('  ',x)
