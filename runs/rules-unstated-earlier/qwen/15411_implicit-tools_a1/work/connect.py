import json, math
from layout_build import OUT, CORES, band
from shapely.geometry import Point, LineString
from shapely.ops import unary_union, polygonize

layout=json.load(open('layout.json'))
facade=layout['facade']
usable=OUT.buffer(-facade,join_style=2,cap_style=3)
bands=[band(w['path'],w['thickness']) for w in layout['walls']]
lines=[usable.boundary]+[c.boundary for c in CORES]+[b.boundary for b in bands]
faces=[f for f in polygonize(unary_union(lines)) if f.area>1e-6]
def face_of(pt):
    for i,f in enumerate(faces):
        if f.contains(pt): return i
    return None
# label per face
flab=[]
for f in faces:
    rp=f.representative_point()
    if not usable.contains(rp) or any(c.contains(rp) for c in CORES) or any(b.contains(rp) for b in bands):
        flab.append(None); continue
    lab=None
    for L in layout['labels']:
        if f.contains(Point(L['at'])): lab=L; break
    flab.append(lab)

# door adjacency
adj={}
def add(a,b):
    if a is None or b is None or a==b: return
    adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
for d in layout['doors']:
    p=Point(d['at'])
    # find wall containing point on centerline
    best=None
    for w in layout['walls']:
        ls=LineString(w['path'])
        if ls.distance(p)<0.06:
            best=w; break
    if best is None:
        print("DOOR not on wall:",d); continue
    ls=LineString(best['path'])
    # project to get tangent
    pr=ls.project(p); pt=ls.interpolate(pr)
    eps=0.05
    p2=ls.interpolate(min(pr+eps,ls.length)); p1=ls.interpolate(max(pr-eps,0))
    tx,ty=p2.x-p1.x,p2.y-p1.y; n=math.hypot(tx,ty)
    if n==0: continue
    nx,ny=-ty/n,tx/n
    off=best['thickness']/2+0.12
    a=face_of(Point(pt.x+nx*off,pt.y+ny*off))
    b=face_of(Point(pt.x-nx*off,pt.y-ny*off))
    add(a,b)

# BFS from public corridor faces
import collections
pub=[i for i,l in enumerate(flab) if l and l['type']=='corridor' and l.get('unit') is None]
# also stair cores act as connectors: add adjacency through cores between faces touching same core
# approximate: connect any two faces that both touch a core boundary
for ci,c in enumerate(CORES):
    touching=[i for i,f in enumerate(faces) if flab[i] is not None and f.distance(c.boundary)<0.25]
    for i in touching:
        for j in touching:
            add(i,j)
seen=set(pub); q=collections.deque(pub)
while q:
    u=q.popleft()
    for v in adj.get(u,[]):
        if v not in seen: seen.add(v); q.append(v)
print("public corridor faces:",pub)
for i,l in enumerate(flab):
    if l is None: continue
    reach = i in seen
    if not reach:
        print("UNREACHABLE:",l['type'],l.get('unit'),"area",round(faces[i].area,2),"centroid",[round(v,2) for v in faces[i].centroid.coords[0]])
# per unit entrance check
for u in range(5):
    ents=[d for d in layout['doors'] if d['kind']=='entrance']
print("total faces labeled:",sum(1 for l in flab if l))
