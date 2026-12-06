import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import collections

outline=[[2.94,14.13],[1.57,13.61],[0.6,16.2],[1.97,16.72],[0.42,20.83],[0.16,20.73],[0.0,21.16],[6.18,23.47],[10.81,25.21],[10.97,24.79],[10.62,24.65],[12.16,20.55],[13.53,21.06],[14.5,18.47],[13.13,17.96],[13.67,16.51],[14.89,13.26],[14.93,13.28],[15.23,12.48],[15.77,11.03],[17.12,11.54],[18.07,9.0],[16.72,8.5],[18.29,4.31],[18.3,4.31],[18.44,3.94],[12.63,1.76],[7.93,0.0],[7.79,0.38],[8.07,0.48],[6.57,4.49],[6.53,4.59],[5.16,4.07],[4.19,6.67],[5.54,7.18],[4.52,9.9]]
core=[[9.35,13.01],[8.94,14.11],[10.4,14.66],[10.51,14.38],[13.65,15.55],[14.54,13.19],[11.4,12.01],[11.53,11.66],[10.09,11.12],[9.64,12.31],[9.53,12.27],[9.53,12.29],[9.26,12.19],[9.01,12.87],[9.2,12.94],[9.2,12.95]]
prog={0:52,1:44,2:44,3:52}
d=json.load(open('layout.json'))
FAC=d['facade']
OL=Polygon(outline); CO=Polygon(core)
usable=OL.buffer(-FAC,join_style=2)
bands=[CO.buffer(0.075,join_style=2)]
for w in d['walls']:
    bands.append(LineString(w['path']).buffer(max(w['thickness'],0.001)/2,cap_style=2,join_style=2))
faces=usable.difference(unary_union(bands))
polys=[g for g in (faces.geoms if faces.geom_type!='Polygon' else [faces]) if g.geom_type=='Polygon']
def face_of(pt):
    for i,g in enumerate(polys):
        if g.contains(Point(pt)): return i
    return None
res=collections.defaultdict(dict); assigned=[]
for lab in d['labels']:
    f=face_of(lab['at']); assigned.append((lab,f))
    if f is None: print("LABEL IN WALL/UNUSED",lab); continue
    u=lab.get('unit'); res[u][lab['type']]=res[u].get(lab['type'],0)+polys[f].area
print("=== GLOBAL VALIDATION ===")
for u in range(4):
    tot=sum(res[u].values()); dev=tot-prog[u]
    print(f"unit {u}: net {tot:.2f} target {prog[u]} dev {dev:+.2f} ({dev/prog[u]*100:+.1f}%) rooms {sorted(res[u])}")
print("public corridor",round(res[None].get('corridor',0),2))
# room count check (2.5 rooms = living+bedroom+kitchen)
for u in range(4):
    need={'living','bedroom','kitchen','bathroom'}
    if not need.issubset(res[u]): print("MISSING ROOMS",u,need-set(res[u]))
# windows
near=OL.buffer(-FAC+0.08,join_style=2)
for lab,f in assigned:
    if lab['type'] in ('living','bedroom','kitchen') and f is not None:
        if polys[f].intersection(near).area<0.05: print("NO WINDOW",lab)
# label clear of walls
for lab in d['labels']:
    p=Point(lab['at'])
    if not usable.contains(p): print("LABEL OUTSIDE USABLE",lab)
# doors on walls
for dr in d['doors']:
    p=Point(dr['at']); ok=False
    for w in d['walls']:
        if LineString(w['path']).distance(p)<0.06: ok=True;break
    if not ok: print("DOOR OFF WALL",dr)
# connectivity
adj=collections.defaultdict(set)
def link(a,b):
    if a is not None and b is not None and a!=b: adj[a].add(b);adj[b].add(a)
for dr in d['doors']:
    p=dr['at']
    for w in d['walls']:
        ls=LineString(w['path'])
        if ls.distance(Point(p))<0.06:
            pr=ls.project(Point(p)); a=ls.interpolate(max(0,pr-0.1)); b=ls.interpolate(min(ls.length,pr+0.1))
            dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy)
            if n==0: break
            nx,ny=-dy/n,dx/n; off=w['thickness']/2+0.03
            link(face_of((p[0]+nx*off,p[1]+ny*off)),face_of((p[0]-nx*off,p[1]-ny*off))); break
for w in d['walls']:
    if w['thickness']==0:
        ls=LineString(w['path'])
        for fr in (0.2,0.5,0.8):
            pt=ls.interpolate(fr,normalized=True); pr=ls.project(pt)
            a=ls.interpolate(max(0,pr-0.1)); b=ls.interpolate(min(ls.length,pr+0.1))
            dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy)
            if n==0: continue
            nx,ny=-dy/n,dx/n
            link(face_of((pt.x+nx*0.02,pt.y+ny*0.02)),face_of((pt.x-nx*0.02,pt.y-ny*0.02)))
lf={(lab.get('unit'),lab['type']):f for lab,f in assigned}
def reach(s):
    seen={s};st=[s]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y);st.append(y)
    return seen
pub=reach(lf[(None,'corridor')])
for u in range(4):
    uf=lf[(u,'corridor')]
    for typ in ('living','bedroom','kitchen','bathroom'):
        if lf[(u,typ)] not in reach(uf): print("DISCONNECTED",u,typ)
    if uf not in pub: print("UNIT NOT PUBLIC-REACHABLE",u)
print("=== DONE ===")
