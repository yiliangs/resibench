import math
from shapely.geometry import Point, LineString
from shapely.ops import unary_union, nearest_points
from shapely import get_parts
import finalize as F, check
from check import P, INNER, CORES_U, wall_poly

wu=unary_union([wall_poly(w) for w in F.walls if w['thickness']>0])
free=INNER.difference(CORES_U).difference(wu)
comps=[c for c in get_parts(free) if c.area>1e-6]
room=[]
for c in comps:
    lab=None
    for l in F.labels:
        if c.contains(Point(l['at'])): lab=l; break
    room.append({'poly':c,'lab':lab})

def comp_at(pt):
    for i,r in enumerate(room):
        if r['poly'].contains(Point(pt)) or r['poly'].distance(Point(pt))<0.02:
            return i
    return None

# door adjacency: sample points just off the door along wall normal
def door_ends(d):
    pt=Point(d['at'])
    # find wall containing door
    best=None;bd=1e9
    for w in F.walls:
        if w['thickness']==0: continue
        ls=LineString(w['path'])
        dd=ls.distance(pt)
        if dd<bd: bd=dd; best=w
    if best is None or bd>0.3: return None
    ls=LineString(best['path'])
    # tangent at nearest point
    np=nearest_points(ls,pt)[0]
    # find segment
    coords=list(best['path'])
    tan=None
    for a,b in zip(coords,coords[1:]):
        seg=LineString([a,b])
        if seg.distance(pt)<0.05:
            tan=(b[0]-a[0],b[1]-a[1]); break
    if tan is None: tan=(1,0)
    L=math.hypot(*tan); n=(-tan[1]/L,tan[0]/L)
    off=best['thickness']/2+0.05
    p1=(d['at'][0]+n[0]*off, d['at'][1]+n[1]*off)
    p2=(d['at'][0]-n[0]*off, d['at'][1]-n[1]*off)
    return comp_at(p1),comp_at(p2)

edges=[]
for d in F.doors:
    e=door_ends(d)
    if e and e[0] is not None and e[1] is not None and e[0]!=e[1]:
        edges.append((e[0],e[1],d['kind']))
    else:
        print('DOOR not connecting two comps:',d,'->',e)

# union find
parent=list(range(len(room)))
def find(a):
    while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
    return a
def union(a,b): parent[find(a)]=find(b)
for a,b,k in edges: union(a,b)

print('=== UNIT CONNECTIVITY ===')
for u in [0,1,2]:
    idx=[i for i,r in enumerate(room) if r['lab'] and r['lab'].get('unit')==u]
    roots=set(find(i) for i in idx)
    print('unit',u,'rooms',len(idx),'connected groups',len(roots), 'OK' if len(roots)==1 else 'FAIL')
    if len(roots)>1:
        for i in idx: print('   ',room[i]['lab']['type'],'group',find(i))

print('=== CIRCULATION 25/26 ===')
public={'living','dining','corridor'}
for u in [0,1,2]:
    idx=[i for i,r in enumerate(room) if r['lab'] and r['lab'].get('unit')==u]
    # entrance room
    ent=[i for i in idx if any(k=='entrance' and (a==i or b==i) for a,b,k in edges)]
    # build adj
    adj={i:[] for i in idx}
    for a,b,k in edges:
        if a in adj and b in adj: adj[a].append(b); adj[b].append(a)
    # BFS from entrance through public rooms only
    start=ent[0] if ent else None
    seen=set()
    if start is not None:
        stack=[start]; seen.add(start)
        while stack:
            x=stack.pop()
            for y in adj[x]:
                if y in seen: continue
                if room[y]['lab']['type'] in public:
                    seen.add(y); stack.append(y)
    # every non-balcony/storage room: public reachable, or private adjacent to a reachable public room
    bad=[]
    for i in idx:
        t=room[i]['lab']['type']
        if t in ('balcony','storeroom'): continue
        if i in seen: continue
        if any(y in seen for y in adj[i]): continue
        bad.append(t)
    print('unit',u,'entrance room',room[start]['lab']['type'] if start is not None else None,
          'public-start', room[start]['lab']['type'] in public if start is not None else False,
          'unreached-via-public',bad)
