import json, math
import build as b
from shapely.geometry import Point, LineString
from shapely.ops import unary_union

lay=json.load(open('/home/agent/work/layout.json'))
polys,adj=b.door_graph(lay)
# label regions
lab_of={}
for lab in lay['labels']:
    p=Point(lab['at'])
    for i,q in enumerate(polys):
        if q.covers(p): lab_of[i]=lab; break
# room areas
print('--- rooms ---')
for i,q in enumerate(polys):
    l=lab_of.get(i)
    if l: print(l.get('unit'),l['type'],round(q.area,2))
# connectivity per unit
from collections import deque
# open adjacency: regions sharing boundary length (zero-wall / open plan)
openadj={i:set() for i in range(len(polys))}
for i in range(len(polys)):
    for j in range(i+1,len(polys)):
        if polys[i].distance(polys[j])<1e-3:
            openadj[i].add(j); openadj[j].add(i)
fulladj={i:adj[i]|openadj[i] for i in range(len(polys))}
def bfs(start):
    seen={start}; dq=deque([start])
    while dq:
        x=dq.popleft()
        for y in fulladj[x]:
            if y not in seen: seen.add(y); dq.append(y)
    return seen
print('--- connectivity ---')
for u in range(6):
    rooms=[i for i,l in lab_of.items() if l.get('unit')==u]
    start=rooms[0]
    comp=bfs(start)
    missing=[i for i in rooms if i not in comp]
    print('unit',u,'rooms',len(rooms),'unreachable',[(lab_of[i]['type']) for i in missing])
# public corridors reach stairs?
pub=[i for i,l in lab_of.items() if l['type']=='corridor' and l.get('unit') is None]
for i in pub:
    touches=[c['type'] for c,core in zip(b.inp['cores'],b.CORES) if polys[i].distance(core)<0.05]
    print('public corridor',round(polys[i].area,1),'touches cores',touches)
# entrance doors connect unit to public?
print('--- entrance doors ---')
for d in lay['doors']:
    if d['kind']!='entrance': continue
    p=Point(d['at'])
    # find adjacent regions via door_graph logic offset
    best=None;bd=1e9
    for w in lay['walls']:
        ls=LineString(w['path']); dd=ls.distance(p)
        if dd<bd: bd=dd;best=w
    ls=LineString(best['path']); pr=ls.project(p)
    p2=ls.interpolate(min(ls.length,pr+0.05)); p0=ls.interpolate(max(0,pr-0.05))
    tx,ty=p2.x-p0.x,p2.y-p0.y; L=math.hypot(tx,ty) or 1
    nx,ny=-ty/L,tx/L
    a=Point(d['at'][0]+nx*0.25,d['at'][1]+ny*0.25); bp=Point(d['at'][0]-nx*0.25,d['at'][1]-ny*0.25)
    ia=[i for i,q in enumerate(polys) if q.covers(a)]; ib=[i for i,q in enumerate(polys) if q.covers(bp)]
    la=lab_of.get(ia[0]) if ia else None; lb=lab_of.get(ib[0]) if ib else None
    print(d['at'],(la.get('unit'),la['type']) if la else None,(lb.get('unit'),lb['type']) if lb else None)
# cores clear of walls/labels
print('--- core clearance ---')
for c,core in zip(b.inp['cores'],b.CORES):
    for w in lay['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0 and ls.intersects(core.buffer(-0.02)):
            print('WALL in core',c['type'],w['path'])
    for lab in lay['labels']:
        if core.covers(Point(lab['at'])): print('LABEL in core',lab)
print('unused', round(sum(q.area for i,q in enumerate(polys) if i not in lab_of),2))
