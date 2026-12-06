import json, math
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
import checker

data = checker.load()
layout = json.load(open('/home/agent/work/layout.json'))
faces, inner, cores, wu = checker.build_faces(layout, data)
res = checker.assign(faces, layout)

def face_at(p):
    for i,(f,lab) in enumerate(res):
        if f.contains(Point(p)):
            return i
    return None

def wall_dir_at(pt):
    P = Point(pt)
    best=None
    for w in layout['walls']:
        ls = LineString(w['path'])
        if ls.distance(P) <= w['thickness']/2 + 0.02:
            # direction of nearest segment
            coords = list(ls.coords)
            bd=1e9; d=(1,0)
            for a,b in zip(coords[:-1],coords[1:]):
                seg=LineString([a,b])
                dd=seg.distance(P)
                if dd<bd:
                    bd=dd; dx=b[0]-a[0]; dy=b[1]-a[1]; n=math.hypot(dx,dy); d=(dx/n,dy/n)
            best=(w['thickness'],d)
    return best

# door adjacency
edges=[]
print('--- doors ---')
for dr in layout['doors']:
    pt=dr['at']; wd=wall_dir_at(pt)
    if wd is None:
        print('DOOR NOT IN WALL', dr); continue
    t,(dx,dy)=wd; nx,ny=-dy,dx
    off=t/2+0.06
    a=face_at((pt[0]+nx*off, pt[1]+ny*off))
    b=face_at((pt[0]-nx*off, pt[1]-ny*off))
    la = res[a][1] if a is not None else None
    lb = res[b][1] if b is not None else None
    edges.append((a,b,dr['kind']))
    def desc(l): return 'UNUSED' if l is None else (l['type']+('/u'+str(l['unit']) if 'unit' in l else '/pub'))
    print(dr['kind'], pt, dr['width'], desc(la),'<->',desc(lb))

# connectivity per unit
from collections import defaultdict, deque
# also open (zero-wall) adjacency: faces touching across zero line -> treat as connected
for w in layout['walls']:
    if w['thickness'] > 0: continue
    ls = LineString(w['path']); coords=list(ls.coords)
    for a,b in zip(coords[:-1],coords[1:]):
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
        fa=face_at((mx+nx*0.05,my+ny*0.05)); fb=face_at((mx-nx*0.05,my-ny*0.05))
        if fa is not None and fb is not None:
            edges.append((fa,fb,'open'))
adj=defaultdict(set)
for a,b,k in edges:
    if a is not None and b is not None:
        adj[a].add(b); adj[b].add(a)
print('--- unit connectivity (doors + open) ---')
for u in range(6):
    idxs=[i for i,(f,l) in enumerate(res) if l and l.get('unit')==u]
    if not idxs: continue
    seen={idxs[0]}; q=deque([idxs[0]])
    while q:
        x=q.popleft()
        for y in adj[x]:
            if y not in seen: seen.add(y); q.append(y)
    missing=[res[i][1]['type'] for i in idxs if i not in seen]
    print('unit',u,'rooms',len(idxs),'reachable',len([i for i in idxs if i in seen]),'missing',missing)

# entrance check: each unit has entrance door to public corridor
print('--- entrances ---')
for u in range(6):
    ok=False
    for a,b,k in edges:
        if k!='entrance': continue
        la=res[a][1] if a is not None else None
        lb=res[b][1] if b is not None else None
        pair={la and la.get('unit'), lb and lb.get('unit')}
        types={(la or {}).get('type'),(lb or {}).get('type')}
        if u in pair and 'corridor' in types and (None in pair):
            ok=True
    print('unit',u,'entrance to public corridor:',ok)

# corridor adjacent to stair core?
print('--- corridor-core adjacency ---')
for i,(f,l) in enumerate(res):
    if l and l['type']=='corridor' and 'unit' not in l:
        touch=[j for j,c in enumerate(cores) if f.distance(c)<0.05]
        print('public corridor at',round(f.centroid.x,2),round(f.centroid.y,2),'touches cores',touch)
