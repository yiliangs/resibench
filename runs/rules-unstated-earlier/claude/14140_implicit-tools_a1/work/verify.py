import pickle, json
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
spaces,out,L=pickle.load(open('sp.pkl','rb'))
d=json.load(open('inp.json'))
outline=Polygon(d['outline']); inner=outline.buffer(-out['facade'],join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
lab={}
for (p,ty,un),lb in zip(L,out['labels']):
    for i,s in enumerate(spaces):
        if s.contains(Point(lb['at'])): lab[i]=(ty,un,p)
def sp_at(pt):
    for i,s in enumerate(spaces):
        if s.contains(pt): return i
# wall overlaps with cores
for w in out['walls']:
    if w['thickness']==0: continue
    b=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
    for c in cores:
        a=b.intersection(c).area
        if a>0.001: print('wall overlaps core',round(a,3),w['path'][0])
edges=[]
for dd in out['doors']:
    pt=Point(dd['at']); best=None
    for w in out['walls']:
        pts=w['path']
        for a,b in zip(pts,pts[1:]):
            seg=LineString([a,b])
            if seg.distance(pt)<0.02: best=(a,b,w['thickness'])
    if not best: print('no wall for door',dd); continue
    a,b,t=best; dx,dy=b[0]-a[0],b[1]-a[1]; n=(dx*dx+dy*dy)**.5; nx,ny=-dy/n,dx/n
    off=t/2+0.08
    s1=sp_at(Point(pt.x+nx*off,pt.y+ny*off)); s2=sp_at(Point(pt.x-nx*off,pt.y-ny*off))
    # check door fits within wall segment & both sides
    seg=LineString([a,b]); pr=seg.project(pt)
    if pr<dd['width']/2-0.01 or seg.length-pr<dd['width']/2-0.01: print('door near segment end', lab.get(s1),lab.get(s2))
    # check door width fully abuts both spaces
    for s in (s1,s2):
        for k in (-1,1):
            q=Point(pt.x+k*dx/n*(dd['width']/2-0.05)+(nx if s==s1 else -nx)*off, pt.y+k*dy/n*(dd['width']/2-0.05)+(ny if s==s1 else -ny)*off)
            if sp_at(q)!=s: print('door edge not in same space',dd['at'],lab.get(s))
    edges.append((s1,s2,dd['kind']))
    print(dd['kind'],dd['width'],lab.get(s1,s1)[:2] if s1 is not None else None,'<->',lab.get(s2,s2)[:2] if s2 is not None else None)
# zero walls adjacency
for i in lab:
    for j in lab:
        if i<j and lab[i][1] is not None and lab[i][1]==lab[j][1]:
            inter=spaces[i].intersection(spaces[j])
            if inter.length>0.5: edges.append((i,j,'open'))
# BFS from public corridors
import collections
adj=collections.defaultdict(set)
for a,b,k in edges:
    if a is None or b is None: continue
    adj[a].add(b); adj[b].add(a)
start=[i for i in lab if lab[i][1] is None]
seen=set(start); q=list(start)
while q:
    x=q.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); q.append(y)
for i in lab:
    if i not in seen: print('UNREACHABLE',lab[i])
# public corridor touches staircase
for i in start:
    print('corridor touches stair:',[round(spaces[i].distance(c),3) for c,cc in zip(cores,d['cores']) if cc['type']=='staircase'])
# facade contact for habitable rooms
ext=outline.exterior
for i,(ty,un,p) in lab.items():
    if ty in ('living','bedroom','kitchen','balcony'):
        L_=spaces[i].exterior.intersection(inner.exterior.buffer(0.02)).length
        if L_<1.0: print('NO/LOW facade',ty,un,p,round(L_,2))
    # min dims
    s=spaces[i]; mrr=s.minimum_rotated_rectangle
    xs=mrr.exterior.coords; import math
    e=[math.dist(xs[k],xs[k+1]) for k in range(2)]
    print(f'{ty:10}{str(un):5} area {s.area:6.2f} bbox {min(e):.2f}x{max(e):.2f}')
