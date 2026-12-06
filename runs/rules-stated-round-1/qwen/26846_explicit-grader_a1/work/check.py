import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split, polygonize
from geom import DATA, OUT, to_uv, to_xy

L = json.load(open('layout.json'))
F = L['facade']
cores = [Polygon(c['polygon']) for c in DATA['cores']]
core = unary_union(cores)
facade_band = OUT.difference(OUT.buffer(-F))
bands = [facade_band] + [LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
                         for w in L['walls'] if w['thickness']>0] + cores
solid = unary_union(bands)
free = OUT.difference(solid)
# split by zero walls (extend)
def ext(path):
    pts=[tuple(p) for p in path]
    a,b=pts[0],pts[1]; du,dv=b[0]-a[0],b[1]-a[1]; ln=math.hypot(du,dv)
    pts[0]=(a[0]-du/ln*1.5,a[1]-dv/ln*1.5)
    a,b=pts[-2],pts[-1]; du,dv=b[0]-a[0],b[1]-a[1]; ln=math.hypot(du,dv)
    pts[-1]=(b[0]+du/ln*1.5,b[1]+dv/ln*1.5)
    return LineString(pts)
zero=[ext(w['path']) for w in L['walls'] if w['thickness']==0]
polys=[free] if free.geom_type=='Polygon' else list(free.geoms)
for zl in zero:
    nxt=[]
    for p in polys:
        if zl.intersects(p):
            try:
                parts=list(split(p,zl).geoms)
                nxt.extend([q for q in parts if q.geom_type=='Polygon'])
            except Exception: nxt.append(p)
        else: nxt.append(p)
    polys=nxt
polys=[p for p in polys if p.area>0.02]

rooms=[]  # (poly, label)
for p in polys:
    lab=None
    for l in L['labels']:
        if p.contains(Point(l['at'])): lab=l; break
    rooms.append((p,lab))
def room_at(pt):
    for i,(p,lab) in enumerate(rooms):
        if p.contains(Point(pt)) or p.distance(Point(pt))<0.03: return i
    return None

# door adjacency
adj={i:set() for i in range(len(rooms))}
door_info=[]
for d,(puv) in zip(L['doors'], [None]*len(L['doors'])):
    pass
# recompute door uv from xy
def to_uv_pt(p): return to_uv(p)
for d in L['doors']:
    p=d['at']; w=d['width']
    # find wall orientation
    horiz=None; tt=None
    for wl in L['walls']:
        path=wl['path']
        for a,b in zip(path[:-1],path[1:]):
            seg=LineString([a,b])
            if seg.distance(Point(p))<0.06:
                horiz=abs(a[1]-b[1])<1e-6; tt=wl['thickness']; break
        if horiz is not None: break
    off=tt/2+0.12
    if horiz:
        s1=(p[0],p[1]+off); s2=(p[0],p[1]-off)
    else:
        s1=(p[0]+off,p[1]); s2=(p[0]-off,p[1])
    r1=room_at(s1); r2=room_at(s2)
    door_info.append((d,r1,r2))
    if r1 is not None and r2 is not None:
        adj[r1].add(r2); adj[r2].add(r1)
# zero-line openings adjacency (sample along full length)
for wl in L['walls']:
    if wl['thickness']==0:
        path=wl['path']
        for a,b in zip(path[:-1],path[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1]; ln=math.hypot(dx,dy)
            nx,ny=-dy/ln*0.12,dx/ln*0.12
            n=max(2,int(ln/0.25))
            for k in range(n+1):
                t=k/n; mid=(a[0]+dx*t,a[1]+dy*t)
                r1=room_at((mid[0]+nx,mid[1]+ny)); r2=room_at((mid[0]-nx,mid[1]-ny))
                if r1 is not None and r2 is not None and r1!=r2:
                    adj[r1].add(r2); adj[r2].add(r1)

print('=== rooms ===')
for i,(p,lab) in enumerate(rooms):
    print(i, lab['type'] if lab else 'UNUSED', lab.get('unit') if lab else '', round(p.area,2), 'adj', sorted(adj[i]))

# unit connectivity
for u in (0,1):
    idx=[i for i,(p,lab) in enumerate(rooms) if lab and lab.get('unit')==u]
    seen={idx[0]}; stack=[idx[0]]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in idx and y not in seen: seen.add(y); stack.append(y)
    print(f'unit {u} connected: {len(seen)}/{len(idx)}', 'OK' if len(seen)==len(idx) else 'FAIL')

# entrance doors
for d,r1,r2 in door_info:
    if d['kind']=='entrance':
        labs=[rooms[r][1] if r is not None else None for r in (r1,r2)]
        print('entrance', d['at'], '->', [(l['type'],l.get('unit')) if l else None for l in labs])

# glazing + proportion for bedrooms/living
inner=OUT.buffer(-F).boundary
print('=== bedroom/living checks ===')
for p,lab in rooms:
    if lab and lab['type'] in ('bedroom','living'):
        gl=p.boundary.intersection(inner.buffer(0.03)).length
        rr=p.minimum_rotated_rectangle
        xs,ys=rr.exterior.coords.xy
        import itertools
        edges=[math.hypot(xs[i+1]-xs[i],ys[i+1]-ys[i]) for i in range(4)]
        short,long_=min(edges),max(edges)
        ok_gl = gl*1.4 >= p.area/10
        print(f"u{lab['unit']} {lab['type']} area={p.area:.2f} facade={gl:.2f} glazOK={ok_gl} ratio={short/long_:.2f} min10={p.area>=10}")

# public corridor width: erode by 0.6
pub=[p for p,lab in rooms if lab and lab['type']=='corridor' and lab.get('unit') is None]
if pub:
    cp=unary_union(pub)
    er=cp.buffer(-0.6)
    print('corridor area', round(cp.area,2), 'eroded parts', er.geom_type, 'touches core', er.distance(core)<0.7)
print('unit nets', {u:round(sum(p.area for p,lab in rooms if lab and lab.get('unit')==u),2) for u in (0,1)})
