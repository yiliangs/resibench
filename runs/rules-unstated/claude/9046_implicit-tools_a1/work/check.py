import json, sys
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import numpy as np
sys.argv=[sys.argv[0]]+sys.argv[1:]
exec(open('build.py').read().split("# render")[0].replace("res, Wu, ua = evaluate(DL, L)","res, Wu, ua = evaluate(DL, L, verbose=False)"))
spaces = res
def space_at(pt):
    for i,(l,p) in enumerate(spaces):
        if p.contains(Point(pt)): return i
    return None
def name(i): 
    if i is None: return 'NONE'
    l=spaces[i][0]; return f"{l['type']}{l.get('unit','P')}#{i}"
edges=[]
for d in doors:
    x,y=d['at']; best=None
    for w in walls:
        if w['thickness']==0: continue
        ls=LineString(w['path'])
        if ls.distance(Point(x,y))<0.02:
            # find segment
            pts=w['path']
            for a,b in zip(pts[:-1],pts[1:]):
                seg=LineString([a,b])
                if seg.distance(Point(x,y))<0.02: best=(a,b,w['thickness'])
    if not best: print('DOOR NOT IN WALL',d); continue
    a,b,t=best; a=np.array(a);b=np.array(b); u=(b-a)/np.linalg.norm(b-a); n=np.array([-u[1],u[0]])
    c=np.array([x,y]); off=t/2+0.1
    sides=[]
    for s in (1,-1):
        ids=set(space_at(c+s*n*off+k*u*(d['width']/2-0.03)) for k in (-1,0,1))
        sides.append(ids)
    ok = all(len(s)==1 and None not in s for s in sides)
    s1=list(sides[0])[0]; s2=list(sides[1])[0]
    # check door within wall segment
    proj=np.dot(c-a,u); L_=np.linalg.norm(b-a)
    if not ok or s1==s2: print('BAD DOOR', d, [ [name(i) for i in s] for s in sides])
    edges.append((s1,s2,d['kind']))
# zero walls adjacency
for w in walls:
    if w['thickness']>0: continue
    pts=w['path']
    for a,b in zip(pts[:-1],pts[1:]):
        a=np.array(a);b=np.array(b);u=(b-a)/np.linalg.norm(b-a);n=np.array([-u[1],u[0]])
        for f in np.linspace(0.2,0.8,4):
            c=a+(b-a)*f
            i=space_at(c+n*0.05); j=space_at(c-n*0.05)
            if i is not None and j is not None and i!=j: edges.append((i,j,'open'))
# connectivity per unit
import collections
adj=collections.defaultdict(set)
for i,j,k in edges: adj[i].add(j); adj[j].add(i)
pub=[i for i,(l,p) in enumerate(spaces) if 'unit' not in l]
seen=set(pub); st=list(pub)
while st:
    i=st.pop()
    for j in adj[i]:
        if j not in seen: seen.add(j); st.append(j)
for i,(l,p) in enumerate(spaces):
    if i not in seen: print('UNREACHABLE', name(i))
# check unit door crossings: doors between different units
for i,j,k in edges:
    ui=spaces[i][0].get('unit'); uj=spaces[j][0].get('unit')
    if ui!=uj and k!='entrance': print('CROSS-UNIT', name(i), name(j), k)
    if ui==uj and k=='entrance': print('ENTRANCE INSIDE UNIT', name(i), name(j))
# each unit: number of entrances
cnt=collections.Counter()
for i,j,k in edges:
    if k=='entrance':
        for s in (i,j):
            if 'unit' in spaces[s][0]: cnt[spaces[s][0]['unit']]+=1
print('entrances', dict(cnt))
