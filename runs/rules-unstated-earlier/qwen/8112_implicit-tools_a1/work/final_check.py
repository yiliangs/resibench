import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from collections import defaultdict, deque

L=json.load(open('/home/agent/work/layout.json'))
DATA=json.load(open('/home/agent/work/input.json'))
OUT=Polygon(DATA['outline']); CORES=[Polygon(c['polygon']) for c in DATA['cores']]
facade=L['facade']
interior=OUT.buffer(-facade,join_style=2)
walls=[(LineString(w['path']),w['thickness']) for w in L['walls']]
bands=[ls.buffer(max(th,0.001)/2,cap_style=2,join_style=2) for ls,th in walls]
bandU=unary_union(bands).intersection(OUT)
free=interior.difference(bandU).difference(unary_union(CORES))
polys=[]
def collect(g):
    if g.geom_type=='Polygon': polys.append(g)
    elif g.geom_type=='MultiPolygon':
        for gg in g.geoms: polys.append(gg)
collect(free)
lab2poly={}; poly2lab={}
for i,lab in enumerate(L['labels']):
    for j,poly in enumerate(polys):
        if poly.contains(Point(lab['at'])):
            lab2poly[i]=j; poly2lab.setdefault(j,[]).append(lab); break
def space_at(pt):
    for j,poly in enumerate(polys):
        if poly.contains(Point(pt)):
            labs=poly2lab.get(j,[])
            if labs:
                l=labs[0]; return 'public' if 'unit' not in l else f"u{l['unit']}:{l['type']}"
            return 'unused'
    for k,c in enumerate(CORES):
        if c.contains(Point(pt)): return f'STAIR{k}'
    return 'outside'
def door_normal(pt):
    best=None;bd=1e9
    for ls,th in walls:
        d=ls.distance(Point(pt))
        if d<bd: bd=d;best=ls
    # local direction via nearest segment
    coords=list(best.coords); ns=[]
    for a,b in zip(coords[:-1],coords[1:]):
        ax,ay=a;bx,by=b; dx,dy=bx-ax,by-ay; ln=math.hypot(dx,dy)
        if ln==0: continue
        t=max(0,min(1,((pt[0]-ax)*dx+(pt[1]-ay)*dy)/(ln*ln)))
        px,py=ax+t*dx,ay+t*dy
        if math.hypot(px-pt[0],py-pt[1])<bd+1e-6:
            ns=(-dy/ln,dx/ln)
    return ns,bd
edges=[]; bad=[]
for d in L['doors']:
    pt=d['at']; n,bd=door_normal(pt)
    onwall=bandU.contains(Point(pt))
    e=0.13
    a=(pt[0]+n[0]*e,pt[1]+n[1]*e); b=(pt[0]-n[0]*e,pt[1]-n[1]*e)
    sa=space_at(a); sb=space_at(b)
    if not onwall or sa==sb or 'outside' in (sa,sb):
        bad.append((d,sa,sb,onwall,bd))
    edges.append((sa,sb,d['kind']))
# open plan from zero-thickness walls
for ls,th in walls:
    if th==0:
        c=list(ls.coords); ms=(c[0][0]+c[-1][0])/2; mt=(c[0][1]+c[-1][1])/2
        dx=c[-1][0]-c[0][0]; dy=c[-1][1]-c[0][1]; ln=math.hypot(dx,dy)
        n=(-dy/ln,dx/ln); e=0.05
        sa=space_at((ms+n[0]*e,mt+n[1]*e)); sb=space_at((ms-n[0]*e,mt-n[1]*e))
        if sa!=sb and 'outside' not in (sa,sb) and 'unused' not in (sa,sb):
            edges.append((sa,sb,'open'))
print("BAD DOORS:",bad if bad else "none")
adj=defaultdict(set)
for a,b,k in edges: adj[a].add(b); adj[b].add(a)
targets={0:54,1:45,2:53,3:54,4:53,5:44}
print("CONNECTIVITY:")
allok=True
for u in sorted(targets):
    rooms=[f"u{u}:{l['type']}" for l in L['labels'] if l.get('unit')==u]
    ent=[a for a,b,k in edges if k=='entrance' and (a.startswith(f'u{u}:') or b.startswith(f'u{u}:'))]
    start=ent[0] if ent else None
    seen=set(); dq=deque([start]) if start else deque()
    while dq:
        x=dq.popleft()
        if x in seen: continue
        seen.add(x)
        for y in adj[x]:
            if y.startswith(f'u{u}:') and y not in seen: dq.append(y)
    miss=[r for r in rooms if r not in seen]
    if miss: allok=False
    print(f"  unit{u}: entrance={start} missing={miss}")
print("ALL CONNECTED:",allok)
# entrance connects to public or stair?
print("ENTRANCE TARGETS:")
for a,b,k in edges:
    if k=='entrance':
        pub = a in ('public','STAIR0','STAIR1') or b in ('public','STAIR0','STAIR1')
        print(f"  {a} <-> {b}  to_public/stair={pub}")
