import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('/home/agent/work/layout.json'))
OUT=[[3.63,8.4],[3.57,8.42],[3.57,8.43],[2.14,8.81],[0.15,9.33],[0.13,9.22],[0.0,9.26],[0.42,10.87],[0.31,10.9],[1.72,16.29],[1.9,16.24],[2.01,16.66],[2.36,18.01],[2.18,18.06],[2.32,18.6],[3.44,22.86],[3.67,22.8],[3.68,22.82],[4.75,22.54],[9.85,21.2],[11.42,20.79],[20.51,18.41],[20.63,18.38],[20.82,18.33],[21.72,18.09],[21.95,18.03],[22.82,17.8],[31.01,15.65],[34.96,14.62],[38.74,13.63],[38.74,13.61],[38.97,13.55],[37.91,9.47],[37.71,8.74],[37.54,8.79],[37.07,7.01],[37.25,6.96],[36.79,5.21],[35.84,1.57],[35.71,1.6],[35.29,0.0],[35.16,0.03],[35.19,0.14],[34.23,0.4],[31.8,1.03],[31.79,0.99],[31.72,1.01],[31.73,1.05],[21.3,3.78],[21.3,3.77],[21.23,3.78],[21.24,3.8],[18.08,4.63],[17.72,4.72],[17.72,4.71],[17.65,4.73],[17.66,4.74],[16.27,5.1],[14.15,5.66],[14.14,5.65],[14.11,5.65],[14.08,5.66],[14.08,5.68],[3.64,8.42]]
CORES=[[[16.42,14.78],[15.54,11.41],[14.13,11.78],[14.48,13.11],[14.28,13.17],[9.04,14.54],[9.57,16.57],[13.05,15.66]],[[24.59,10.45],[24.25,9.12],[22.84,9.49],[23.72,12.86],[30.56,11.06],[30.03,9.03],[24.73,10.42],[24.73,10.41]]]
outline=Polygon(OUT); cores=unary_union([Polygon(c) for c in CORES]); F=d['facade']
fb=outline.difference(outline.buffer(-F))
wp=[];zl=[];winfo=[]
for w in d['walls']:
    ls=LineString(w['path']); winfo.append((ls,w['thickness']))
    if w['thickness']<=0: zl.append(ls)
    else: wp.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
wu=unary_union(wp) if wp else Polygon()
eps=unary_union([l.buffer(0.004,cap_style=2) for l in zl]) if zl else Polygon()
free=outline.difference(unary_union([fb,wu,cores,eps]))
faces=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
def node(xy):
    p=Point(xy)
    if cores.contains(p): return 'CORE'
    if not outline.contains(p): return 'OUT'
    for i,f in enumerate(faces):
        if f.contains(p): return i
    return 'WALL'
# label node -> (type,unit)
labnode={}
for lab in d['labels']:
    n=node(lab['at'])
    labnode[n]=(lab['type'],lab.get('unit'))
import collections
adj=collections.defaultdict(set)
door_report=[]
for dr in d['doors']:
    p=Point(dr['at']); best=None;bd=1e9
    for ls,t in winfo:
        dd=ls.distance(p)
        if dd<bd: bd=dd;best=(ls,t)
    ls,t=best
    # direction along wall near p
    coords=list(ls.coords); seg=None
    for i in range(len(coords)-1):
        a=Point(coords[i]);b=Point(coords[i+1])
        if LineString([coords[i],coords[i+1]]).distance(p)<0.06:
            seg=(a,b);break
    if seg is None: seg=(Point(coords[0]),Point(coords[1]))
    a,b=seg; dx=b.x-a.x;dy=b.y-a.y;ln=math.hypot(dx,dy);dx/=ln;dy/=ln
    nx,ny=-dy,dx
    def side(sgn):
        for off in (t/2+0.08,t/2+0.18,t/2+0.32,t/2+0.5):
            n=node((p.x+sgn*nx*off,p.y+sgn*ny*off))
            if n!='WALL': return n
        return 'WALL'
    n1=side(1); n2=side(-1)
    adj[n1].add(n2);adj[n2].add(n1)
    door_report.append((dr['kind'],labnode.get(n1),labnode.get(n2)))
print('=== entrance doors ===')
for k,a,b in door_report:
    if k=='entrance': print('  ',a,'<->',b)
# connectivity per unit: BFS from entrance node through unit faces
# find entrance node (unit side)
ent_nodes={}
for dr,(k,a,b) in zip(d['doors'],door_report):
    if k!='entrance': continue
    for n in (a,b):
        if n is not None and n[1] is not None:
            ent_nodes.setdefault(n[1],set())
# BFS over all nodes; check each unit's room nodes connected to its entrance and to CORE/corridor
# build unit room node sets
unit_nodes=collections.defaultdict(set)
for n,(t,u) in labnode.items():
    if u is not None: unit_nodes[u].add(n)
# add entrance unit-side nodes
for dr,(k,a,b) in zip(d['doors'],door_report):
    if k=='entrance':
        for n in (a,b):
            if isinstance(n,int) and n in labnode and labnode[n][1] is not None:
                ent_nodes.setdefault(labnode[n][1],set()).add(n)
def bfs(start):
    seen={start};st=[start]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y);st.append(y)
    return seen
print('=== unit connectivity ===')
for u,nodes in unit_nodes.items():
    starts=ent_nodes.get(u,set())
    ok=False; reach=set()
    for s in starts:
        r=bfs(s); reach|=r
        if nodes<=r: ok=True
    # also check reaches CORE or public corridor
    pub=any(labnode.get(n)==('corridor',None) for n in reach) or ('CORE' in reach)
    print(f'u{u}: all_rooms_reachable={ok} reaches_public={pub} missing={[labnode.get(n) for n in nodes-reach]}')
