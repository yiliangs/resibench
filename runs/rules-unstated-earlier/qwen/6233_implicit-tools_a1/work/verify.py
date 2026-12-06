import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import polygonize, unary_union
from geom import outline, cores, core_union, xy_to_st, CORES

D=json.load(open('layout.json'))
FAC=D['facade']
INTERIOR=outline.buffer(-FAC, join_style=2)
walls=D['walls']; labels=D['labels']; doors=D['doors']
pos=[w for w in walls if w['thickness']>0]; zero=[w for w in walls if w['thickness']==0]
wu=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in pos])
free=INTERIOR.difference(core_union).difference(wu)
lines=unary_union([free.boundary]+[LineString(w['path']) for w in zero])
polys=[g for g in polygonize(lines) if free.contains(g.representative_point())]
# label assignment
lab_of={}
for lab in labels:
    pt=Point(lab['at'])
    if wu.contains(pt) or not INTERIOR.contains(pt):
        print("LABEL IN WALL/OUTSIDE:", lab); continue
    hit=[i for i,g in enumerate(polys) if g.contains(pt)]
    if len(hit)!=1: print("LABEL ambiguous/missing:", lab, hit); continue
    lab_of[hit[0]]=lab
TARGETS={0:80,1:51,2:116,3:114,4:92,5:118}
areas={u:0.0 for u in TARGETS}; unlabeled=[]
for i,g in enumerate(polys):
    if i not in lab_of:
        if g.area>0.3: unlabeled.append((round(g.area,2),[round(v,2) for v in xy_to_st(*g.representative_point().coords[0])]))
        continue
    lab=lab_of[i]
    if 'unit' in lab: areas[lab['unit']]+=g.area
print("unlabeled>0.3:", unlabeled)
for u in sorted(TARGETS):
    print(f"unit {u}: {areas[u]:.1f} / {TARGETS[u]}  ({(areas[u]-TARGETS[u])/TARGETS[u]*100:+.1f}%)")
# doors
def space_at(pt):
    for i,g in enumerate(polys):
        if g.contains(pt): return i
    return None
edges=[]; prob=[]
for dd in doors:
    pt=Point(dd['at']); best=None; bd=1e9
    for w in pos:
        L=LineString(w['path']); d=L.distance(pt)
        if d<bd: bd=d; best=w
    if best is None or bd>0.03: prob.append(("not on wall",dd)); continue
    L=LineString(best['path']); fr=L.project(pt)
    p1=L.interpolate(max(0,fr-0.05)); p2=L.interpolate(min(L.length,fr+0.05))
    dx,dy=p2.x-p1.x,p2.y-p1.y; n=math.hypot(dx,dy)
    nx,ny=-dy/n,dx/n; off=best['thickness']/2+0.08
    a=space_at(Point(pt.x+nx*off,pt.y+ny*off)); b=space_at(Point(pt.x-nx*off,pt.y-ny*off))
    if a is None or b is None: prob.append(("side missing",dd)); continue
    edges.append((a,b,dd['kind']))
    if dd['kind']=='entrance':
        la=lab_of.get(a,{}); lb=lab_of.get(b,{})
        ca=('unit' not in la and la.get('type')=='corridor'); cb=('unit' not in lb and lb.get('type')=='corridor')
        if ca==cb: prob.append(("entrance not unit/corr",dd,la,lb))
print("door problems:", prob)
# connectivity
adj={i:set() for i in range(len(polys))}
for a,b,k in edges: adj[a].add(b); adj[b].add(a)
for i in range(len(polys)):
    for j in range(i+1,len(polys)):
        li=lab_of.get(i); lj=lab_of.get(j)
        if not li or not lj: continue
        if 'unit' not in li or 'unit' not in lj: continue
        if li['unit']!=lj['unit']: continue
        sh=polys[i].boundary.intersection(polys[j].boundary)
        if not sh.is_empty and sh.difference(wu).length>0.25:
            adj[i].add(j); adj[j].add(i)
for u in TARGETS:
    idxs=[i for i,l in lab_of.items() if l.get('unit')==u]
    seen={idxs[0]}; st=[idxs[0]]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    miss=[lab_of[i] for i in idxs if i not in seen]
    if miss: print("UNIT",u,"DISCONNECTED:",miss)
# demising
dem=[]
for i in range(len(polys)):
    li=lab_of.get(i)
    if not li or 'unit' not in li: continue
    for j in range(i+1,len(polys)):
        lj=lab_of.get(j)
        if not lj or 'unit' not in lj or li['unit']==lj['unit']: continue
        sh=polys[i].boundary.intersection(polys[j].boundary)
        if not sh.is_empty and sh.difference(wu).length>0.1: dem.append((li,lj))
    for cp in cores:
        sh=polys[i].boundary.intersection(cp.boundary)
        if not sh.is_empty and sh.difference(wu).length>0.1: dem.append((li,'core'))
print("demising problems:", dem)
# stair access (tolerant)
corr_idx=[i for i,l in lab_of.items() if 'unit' not in l and l.get('type')=='corridor']
cg=polys[corr_idx[0]]
for c,cp in zip(CORES,cores):
    if c['type']=='staircase':
        sh=cg.boundary.intersection(cp.boundary.buffer(0.03))
        print("stair access:", round(sh.difference(wu).length,2))
print("OK verification complete")
