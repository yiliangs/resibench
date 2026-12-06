import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import split
from collections import deque

DATA=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(DATA['outline']); FAC=L['facade']
CORES=[]
for c in DATA['cores']:
    p=c['polygon']
    CORES.append(Polygon(p['exterior'],p.get('holes',[])) if isinstance(p,dict) else Polygon(p))

base=OUT.buffer(-FAC,join_style=2)
for cp in CORES: base=base.difference(cp)
zeros=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']==0: zeros.append(ls)
    else: base=base.difference(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
pieces=[base]
for zl in zeros:
    nxt=[]
    for p in pieces:
        try: nxt.extend(split(p,zl).geoms)
        except Exception: nxt.append(p)
    pieces=nxt
rooms=[]
for p in pieces:
    if p.geom_type=='Polygon': rooms.append(p)
    else: rooms.extend(g for g in p.geoms if g.geom_type=='Polygon')

rid0={id(r):i for i,r in enumerate(rooms)}
tot={}; lab_idx=[]; used=set()
for lab in L['labels']:
    q=Point(lab['at']); r=None
    for i,rm in enumerate(rooms):
        if rm.contains(q): r=rm; used.add(i); break
    u=lab.get('unit')
    if r is None:
        print("LABEL MISSING", lab); lab_idx.append((lab['type'],u,None)); continue
    if u is not None: tot[u]=tot.get(u,0)+r.area
    lab_idx.append((lab['type'],u,rid0[id(r)]))
print("totals:",{k:round(v,1) for k,v in sorted(tot.items())})
print("targets:",{p['unit_index']:p['net_area'] for p in DATA['programme']})
unl=[r for i,r in enumerate(rooms) if i not in used and r.area>0.3]
print("unlabeled>0.3:",round(sum(r.area for r in unl),2))

# door on wall + connectivity
wls=[(LineString(w['path']),w['thickness']) for w in L['walls']]
def onwall(q):
    best=None
    for ls,th in wls:
        d=ls.distance(q)
        if d<=th/2+0.03 and (best is None or d<best[0]): best=(d,ls,th)
    return best
rid={id(r):i for i,r in enumerate(rooms)}
adj={i:set() for i in range(len(rooms))}; ent=[]; floatd=[]
for dr in L['doors']:
    q=Point(dr['at']); b=onwall(q)
    if b is None: floatd.append(dr); continue
    d,ls,th=b
    proj=ls.interpolate(ls.project(q))
    p1=ls.interpolate(max(0,ls.project(q)-0.05)); p2=ls.interpolate(min(ls.length,ls.project(q)+0.05))
    tx,ty=p2.x-p1.x,p2.y-p1.y; n=np.hypot(tx,ty)
    if n==0: continue
    nx,ny=-ty/n,tx/n; off=th/2+0.06; sr=[]
    for sg in (1,-1):
        qq=Point(proj.x+sg*nx*off,proj.y+sg*ny*off)
        for rm in rooms:
            if rm.contains(qq): sr.append(rm); break
    if len(sr)==2:
        a,bb=rid[id(sr[0])],rid[id(sr[1])]; adj[a].add(bb); adj[bb].add(a)
        if dr['kind']=='entrance': ent.append((a,bb))
print("floating doors:",len(floatd))
for u in range(4):
    idxs=[i for t,uu,i in lab_idx if uu==u and i is not None]
    starts=set()
    for a,b in ent:
        if a in idxs: starts.add(a)
        if b in idxs: starts.add(b)
    seen=set(starts); dq=deque(starts)
    while dq:
        x=dq.popleft()
        for y in adj[x]:
            if y in idxs and y not in seen: seen.add(y); dq.append(y)
    miss=[t for t,uu,i in lab_idx if uu==u and i is not None and i not in seen]
    print(f"unit{u}: {len(seen)}/{len(idxs)} reachable, entrance={len(starts)>0}, unreachable={miss}")
# room count check
for u in range(4):
    beds=sum(1 for t,uu,i in lab_idx if uu==u and t=='bedroom')
    liv=sum(1 for t,uu,i in lab_idx if uu==u and t=='living')
    kit=sum(1 for t,uu,i in lab_idx if uu==u and t=='kitchen')
    print(f"unit{u}: bed={beds} living={liv} kitchen={kit} -> rooms={beds+liv+0.5*kit}")
