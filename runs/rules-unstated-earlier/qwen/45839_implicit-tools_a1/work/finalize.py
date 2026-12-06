import json, math
from shapely.geometry import LineString, Point, MultiPolygon
from shapely.ops import unary_union
from design import outline, core, to_xy, to_st
import build as B

res = B.assign(B.build())
polys = [p for p,_ in res]

# door-on-wall check
wallbands = []
for pts, th in B.W:
    if th <= 0: continue
    ls = LineString([to_xy(s,t) for s,t in pts])
    wallbands.append((ls.buffer(th/2.0+0.02, cap_style=2, join_style=2), th))
print('--- door check ---')
for s,t,w,k in B.D:
    p = Point(to_xy(s,t))
    ok = any(b.contains(p) for b,_ in wallbands)
    if not ok: print('DOOR NOT ON WALL', s,t,k)
print('doors total', len(B.D))

# connectivity: spaces adjacent via a door
def space_at(pt):
    for i,p in enumerate(polys):
        if p.buffer(0.03).contains(pt): return i
    return None
adj = {i:set() for i in range(len(polys))}
for s,t,w,k in B.D:
    xy = to_xy(s,t)
    # sample perpendicular to find the two sides: just buffer door and see which spaces touch
    db = Point(xy).buffer(w/2.0+0.05)
    touch = [i for i,p in enumerate(polys) if p.intersects(db)]
    for a in touch:
        for b in touch:
            if a!=b: adj[a].add(b)
# open-plan (zero-thickness) adjacency
for pts, th in B.W:
    if th > 0: continue
    ls = LineString([to_xy(s,t) for s,t in pts]).buffer(0.06)
    touch=[i for i,p in enumerate(polys) if p.intersects(ls)]
    for a in touch:
        for b in touch:
            if a!=b: adj[a].add(b)
# find public corridor node
start = None
for i,(p,lab) in enumerate(res):
    if lab == ('corridor',None) and p.area>2: start=i; break
seen={start}; stack=[start]
while stack:
    x=stack.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); stack.append(y)
print('--- connectivity ---')
for i,(p,lab) in enumerate(res):
    if lab and i not in seen:
        print('UNREACHABLE', lab, round(p.area,2))
print('reachable', len(seen), 'of', len(polys))

net={0:0.,1:0.}
for p,lab in res:
    if lab and lab[1] is not None and lab[0]!='balcony': net[lab[1]]+=p.area
print('NET0',round(net[0],2),'NET1',round(net[1],2))
print('unlabeled',[round(p.area,3) for p,l in res if l is None])

# room count
for u in (0,1):
    c=sum(1 for p,l in res if l and l[1]==u and l[0] in ('living','bedroom'))
    k=sum(0.5 for p,l in res if l and l[1]==u and l[0]=='kitchen')
    print('unit',u,'rooms',c+k)

# emit JSON
def r2(v): return round(v+0.0, 2)
walls=[{'path':[[r2(x),r2(y)] for x,y in (to_xy(s,t) for s,t in pts)],'thickness':th} for pts,th in B.W]
labels=[]
for s,t,typ,u in B.L:
    x,y=to_xy(s,t); d={'at':[r2(x),r2(y)],'type':typ}
    if u is not None: d['unit']=u
    labels.append(d)
doors=[{'at':[r2(to_xy(s,t)[0]),r2(to_xy(s,t)[1])],'width':w,'kind':k} for s,t,w,k in B.D]
out={'facade':B.FAC,'walls':walls,'labels':labels,'doors':doors}
json.dump(out, open('/home/agent/work/layout.json','w'))
print('wrote layout.json: walls',len(walls),'labels',len(labels),'doors',len(doors))
