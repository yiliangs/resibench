import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize

data = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
ox, oy = 21.55, 0.0
dx, dy = -21.55, 25.83
L = math.hypot(dx, dy); ux, uy = dx/L, dy/L; vx, vy = uy, -ux
def tl(p):
    x,y=p[0]-ox,p[1]-oy; return (x*ux+y*uy, x*vx+y*vy)
outline = Polygon([tl(p) for p in data['outline']])
cores = [Polygon([tl(p) for p in c['polygon']]) for c in data['cores']]
FAC = lay['facade']
walls = [([tl(p) for p in w['path']], w['thickness']) for w in lay['walls']]
labels = [(tl(l['at']), l['type'], l.get('unit')) for l in lay['labels']]
doors = [(tl(d['at']), d['width'], d['kind']) for d in lay['doors']]

# thickness limits
assert FAC<=0.45
for path,t in walls: assert t<=0.45, t
# coords 2dp
for w in lay['walls']:
    for p in w['path']:
        assert round(p[0],2)==p[0] and round(p[1],2)==p[1]

inner = outline.buffer(-FAC)
facade_band = outline.difference(inner)
wall_union = unary_union([LineString(path).buffer(t/2, cap_style=2) for path,t in walls if t>0])
core_union = unary_union(cores)
rooms_region = outline.difference(unary_union([facade_band, wall_union, core_union]))
zero_lines = [LineString(path) for path,t in walls if t==0]
faces = list(polygonize(unary_union([rooms_region.boundary]+zero_lines)))
faces = [f for f in faces if f.area>0.05]

# label validity
face_of_label=[]
for p,t,u in labels:
    hit=[i for i,f in enumerate(faces) if f.contains(Point(p))]
    if not hit:
        print('LABEL NOT IN FACE:', t,u,p)
    face_of_label.append(hit[0] if hit else None)

# door on wall check
def nearest_wall_seg(pt):
    best=None
    for path,t in walls:
        if t==0: continue
        ls=LineString(path)
        d=ls.distance(Point(pt))
        if best is None or d<best[0]:
            # find segment
            seg=None
            for a,b in zip(path[:-1],path[1:]):
                s=LineString([a,b])
                if s.distance(Point(pt))<d+1e-6:
                    seg=(a,b,t); break
            best=(d,seg)
    return best
edges=set()
door_face=[]
for pt,w,k in doors:
    d,seg=nearest_wall_seg(pt)
    if d>0.06:
        print('DOOR NOT ON WALL:', k, pt, 'dist',round(d,3)); door_face.append(None); continue
    a,b,t=seg
    dxs=b[0]-a[0]; dys=b[1]-a[1]; ln=math.hypot(dxs,dys)
    nx,ny=-dys/ln, dxs/ln
    off=t/2+0.08
    p1=Point(pt[0]+nx*off, pt[1]+ny*off); p2=Point(pt[0]-nx*off, pt[1]-ny*off)
    f1=[i for i,f in enumerate(faces) if f.contains(p1)]
    f2=[i for i,f in enumerate(faces) if f.contains(p2)]
    if f1 and f2 and f1[0]!=f2[0]:
        edges.add((f1[0],f2[0])); edges.add((f2[0],f1[0]))
        door_face.append((f1[0],f2[0],k))
    else:
        print('DOOR SIDES MISSING:', k, pt, bool(f1),bool(f2))
        door_face.append(None)

# open-plan (0-thickness) adjacency
for path,t in walls:
    if t!=0: continue
    for a,b in zip(path[:-1],path[1:]):
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        dxs=b[0]-a[0]; dys=b[1]-a[1]; ln=math.hypot(dxs,dys) or 1
        nx,ny=-dys/ln,dxs/ln
        p1=Point(mx+nx*0.05,my+ny*0.05); p2=Point(mx-nx*0.05,my-ny*0.05)
        f1=[i for i,f in enumerate(faces) if f.contains(p1)]
        f2=[i for i,f in enumerate(faces) if f.contains(p2)]
        if f1 and f2 and f1[0]!=f2[0]:
            edges.add((f1[0],f2[0])); edges.add((f2[0],f1[0]))
# adjacency graph BFS from public corridor faces
from collections import deque
pub_faces=set(i for i,(p,t,u) in enumerate(labels) if u is None and face_of_label[i] is not None)
# seed also unit-side faces of entrance doors (units may open directly onto a stair core)
for i,(pt,w,k) in enumerate(doors):
    if k!='entrance': continue
    df=door_face[i]
    if df:
        for fi in (df[0],df[1]):
            lab=labels[face_of_label.index(fi)] if fi in face_of_label else None
        # add both faces as sources (one is public/stair side)
        pub_faces.add(df[0]); pub_faces.add(df[1])
    else:
        # one side is a core; find the face side
        d,seg=nearest_wall_seg(pt); a,b,t=seg
        dxs=b[0]-a[0]; dys=b[1]-a[1]; ln=math.hypot(dxs,dys); nx,ny=-dys/ln,dxs/ln; off=t/2+0.08
        for sgn in (1,-1):
            pp=Point(pt[0]+nx*off*sgn, pt[1]+ny*off*sgn)
            for fi,f in enumerate(faces):
                if f.contains(pp): pub_faces.add(fi)
adj={}
for a,b in edges: adj.setdefault(a,set()).add(b)
def bfs(sources):
    seen=set(sources); q=deque(sources)
    while q:
        x=q.popleft()
        for y in adj.get(x,()):
            if y not in seen: seen.add(y); q.append(y)
    return seen
# per-unit internal connectivity from entrance hall
unreach=[]
for u in range(4):
    src=set()
    for i,(pt,w,k) in enumerate(doors):
        if k!='entrance': continue
        df=door_face[i]
        cand=[]
        if df: cand=[df[0],df[1]]
        else:
            d,seg=nearest_wall_seg(pt); a,b,t=seg
            dxs=b[0]-a[0]; dys=b[1]-a[1]; ln=math.hypot(dxs,dys); nx,ny=-dys/ln,dxs/ln; off=t/2+0.08
            for sgn in (1,-1):
                pp=Point(pt[0]+nx*off*sgn, pt[1]+ny*off*sgn)
                cand+=[fi for fi,f in enumerate(faces) if f.contains(pp)]
        for fi in cand:
            if fi in face_of_label:
                li=face_of_label.index(fi)
                if labels[li][2]==u: src.add(fi)
    reach=bfs(src)
    for i,(p,t,uu) in enumerate(labels):
        if uu==u and face_of_label[i] is not None and face_of_label[i] not in reach:
            unreach.append((t,u,round(p[0],1),round(p[1],1)))
print('UNREACHABLE ROOMS:', unreach)
# rooms without any door (excluding open-plan kitchen/living)
face_doorcount={}
for df in door_face:
    if df:
        face_doorcount[df[0]]=face_doorcount.get(df[0],0)+1
        face_doorcount[df[1]]=face_doorcount.get(df[1],0)+1
nodoor=[]
for i,(p,t,u) in enumerate(labels):
    fi=face_of_label[i]
    if fi is None or u is None: continue
    if face_doorcount.get(fi,0)==0 and t not in ('kitchen','living','dining'):
        nodoor.append((t,u))
print('ROOMS WITH NO DOOR:', nodoor)
print('num faces', len(faces), 'edges', len(edges)//2)
print('OK checks done')
