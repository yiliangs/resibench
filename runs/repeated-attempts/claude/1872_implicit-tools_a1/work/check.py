import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('input.json')); L=json.load(open('layout.json'))
out=Polygon(d['outline'])
inner=out.buffer(-L['facade'],join_style=2)
ws=[]
for w in L['walls']:
    ls=LineString(w['path']); t=w['thickness']
    ws.append(ls.buffer(max(t/2,0.002),cap_style=2,join_style=2))
wu=unary_union(ws)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
print('wall/core overlap',round(wu.intersection(cores).area,4))
free=inner.difference(wu).difference(cores)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
areas={};hit=set()
for i,lab in enumerate(L['labels']):
    p=Point(lab['at']); found=[j for j,q in enumerate(polys) if q.contains(p)]
    if not found: print('LABEL MISS',lab); continue
    j=found[0]
    if j in hit: print('DUP label in poly',lab)
    hit.add(j); q=polys[j]
    u=lab.get('unit','pub'); areas.setdefault(u,[]).append((lab['type'],round(q.area,2)))
for j,q in enumerate(polys):
    if j not in hit and q.area>0.05: print('unlabelled',round(q.area,2),q.representative_point())
prog={p['unit_index']:p['net_area'] for p in d['programme']}
for u in sorted(areas,key=str):
    tot=sum(a for _,a in areas[u]); print(u,round(tot,1),prog.get(u),areas[u])
# doors: check in wall
for dr in L['doors']:
    p=Point(dr['at'])
    if not wu.buffer(0.01).contains(p): print('door not in wall',dr)
# connectivity
import math
lab_of={}
for lab in L['labels']:
    p=Point(lab['at'])
    for j,q in enumerate(polys):
        if q.contains(p): lab_of[j]=(lab['type'],lab.get('unit'))
def which(pt):
    for j,q in enumerate(polys):
        if q.distance(pt)<0.02 and j in lab_of: return j
    return None
edges=[]
for dr in L['doors']:
    p=Point(dr['at'])
    # find wall containing
    best=None
    for w in L['walls']:
        ls=LineString(w['path'])
        if ls.distance(p)<0.02 and w['thickness']>0:
            # segment direction
            pts=w['path']
            for a,b in zip(pts,pts[1:]):
                sg=LineString([a,b])
                if sg.distance(p)<0.02: best=(a,b,w['thickness'])
    a,b,t=best
    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    # check door within segment with margin
    proj=((p.x-a[0])*dx+(p.y-a[1])*dy)/n
    if proj<dr['width']/2+0.05 or proj>n-dr['width']/2-0.05: print('door near segment end',dr,round(proj,2),round(n,2))
    o=t/2+0.06
    s1=which(Point(p.x+nx*o,p.y+ny*o)); s2=which(Point(p.x-nx*o,p.y-ny*o))
    # check both sides along door width
    for f in (-dr['width']/2+0.02, dr['width']/2-0.02):
        q=Point(p.x+dx/n*f,p.y+dy/n*f)
        if which(Point(q.x+nx*o,q.y+ny*o))!=s1 or which(Point(q.x-nx*o,q.y-ny*o))!=s2: print('door span crosses rooms',dr)
    edges.append((s1,s2,dr['kind']))
    if s1 is None or s2 is None: print('door side missing',dr,s1,s2)
# zero walls adjacency
for j in lab_of:
    for k in lab_of:
        if j<k and lab_of[j][1]==lab_of[k][1] and lab_of[j][1] is not None:
            inter=polys[j].buffer(0.01).intersection(polys[k].buffer(0.01))
            if inter.area>0.005: edges.append((j,k,'open'))
import collections
g=collections.defaultdict(set)
for a,b,k in edges:
    if a is None or b is None: continue
    g[a].add(b); g[b].add(a)
    if k=='entrance' and not ((lab_of[a][1] is None) ^ (lab_of[b][1] is None)): print('bad entrance',lab_of[a],lab_of[b])
    if k=='room' and lab_of[a][1]!=lab_of[b][1]: print('room door between units',lab_of[a],lab_of[b])
pubs=[j for j in lab_of if lab_of[j][1] is None]
for u in range(6):
    rooms=[j for j in lab_of if lab_of[j][1]==u]
    # reach from public
    seen=set(pubs); st=list(pubs)
    while st:
        x=st.pop()
        for y in g[x]:
            if y not in seen and (lab_of[y][1]==u): seen.add(y); st.append(y)
    miss=[lab_of[j][0] for j in rooms if j not in seen]
    if miss: print('unit',u,'unreachable',miss)
ext=out.exterior
for j,(t,u) in lab_of.items():
    if t in('living','bedroom'):
        dd=polys[j].exterior.distance(ext)
        # facade contact length
        cl=polys[j].buffer(0.33,join_style=2).intersection(out.exterior).length
        print('facade',t,u,round(cl,2))
# staircase adjacency of corridors
for j in pubs:
    near=[c['type'] for c in d['cores'] if c['type']=='staircase' and polys[j].distance(Polygon(c['polygon']))<0.01]
    print('pub corridor',round(polys[j].area,2),near)
print('door count',len(L['doors']))
