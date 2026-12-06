import build
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import math

inner, wu, cu, faces = build.build()
cores = build.CORES

def face_at(p):
    for i,f in enumerate(faces):
        if f.contains(p):
            return i
    return None

def core_at(p):
    for i,c in enumerate(cores):
        if c.contains(p):
            return ('core', build.DATA['cores'][i]['type'])
    return None

# label per face
facelab = {}
for L in build.labels:
    i = face_at(Point(L['at']))
    if i is not None:
        facelab.setdefault(i, L)

adj = {}
def link(a,b):
    if a is None or b is None or a==b: return
    adj.setdefault(a,set()).add(b)
    adj.setdefault(b,set()).add(a)

for d in build.doors:
    p = Point(d['at'])
    # find wall
    best=None; bd=1e9
    for w in build.walls:
        if w['thickness']<=0: continue
        ls=LineString(w['path'])
        dist=ls.distance(p)
        if dist<bd:
            bd=dist; best=w
    if best is None or bd>0.06:
        print('DOOR OFF WALL', d, bd); continue
    ls=LineString(best['path'])
    # direction: use nearest segment
    coords=list(ls.coords)
    seg=None; sd=1e9
    for a,b in zip(coords,coords[1:]):
        s=LineString([a,b]); dd=s.distance(p)
        if dd<sd: sd=dd; seg=(a,b)
    (x1,y1),(x2,y2)=seg
    dx,dy=x2-x1,y2-y1
    L=math.hypot(dx,dy); dx,dy=dx/L,dy/L
    nx,ny=-dy,dx
    off=best['thickness']/2+0.06
    pa=Point(d['at'][0]+nx*off, d['at'][1]+ny*off)
    pb=Point(d['at'][0]-nx*off, d['at'][1]-ny*off)
    def node(pt):
        c=core_at(pt)
        if c: return c
        f=face_at(pt)
        return ('face',f) if f is not None else None
    na,nb=node(pa),node(pb)
    if na is None or nb is None:
        print('DOOR SIDE EMPTY', d, na, nb)
    link(na,nb)

# open-plan (zero thickness) separations also connect spaces
for w in build.walls:
    if w['thickness']!=0: continue
    ls=LineString(w['path'])
    coords=list(ls.coords)
    for a,b in zip(coords,coords[1:]):
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        dx,dy=b[0]-a[0],b[1]-a[1]
        L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
        na=node(Point(mx+nx*0.05,my+ny*0.05)) if False else None
        pa=Point(mx+nx*0.05,my+ny*0.05); pb=Point(mx-nx*0.05,my-ny*0.05)
        def nod(pt):
            f=face_at(pt)
            return ('face',f) if f is not None else None
        link(nod(pa),nod(pb))

# BFS from public corridor
pub = None
for i,L in facelab.items():
    if L['type']=='corridor' and 'unit' not in L:
        pub=('face',i)
seen={pub}; stack=[pub]
while stack:
    n=stack.pop()
    for m in adj.get(n,()):
        if m not in seen:
            seen.add(m); stack.append(m)

print('--- reachability ---')
ok=True
for i,L in facelab.items():
    n=('face',i)
    r = n in seen
    if not r: ok=False
    print(('OK ' if r else 'UNREACHABLE '), L['type'], L.get('unit','-'), round(faces[i].area,2))
for c in [('core','staircase'),('core','elevator')]:
    print(('OK ' if c in seen else 'UNREACHABLE '), c)
    if c not in seen: ok=False
print('ALL REACHABLE' if ok else 'FAILURES PRESENT')
