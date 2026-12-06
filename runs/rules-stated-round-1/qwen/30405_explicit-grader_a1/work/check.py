import json, math, itertools
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.affinity import rotate
import numpy as np

TH = 37.3
data = json.load(open('input.json'))
lay = json.load(open('layout.json'))
OUT = rotate(Polygon(data['outline']), -TH, origin=(0,0))
CORES = [rotate(Polygon(c['polygon']), -TH, origin=(0,0)) for c in data['cores']]
FAC = lay['facade']
A = math.radians(-TH); C,S = math.cos(A), math.sin(A)
def toloc(p): return (p[0]*C - p[1]*S, p[0]*S + p[1]*C)

walls = []
for w in lay['walls']:
    pts = [toloc(p) for p in w['path']]
    walls.append((LineString(pts), w['thickness']))
labels = [(toloc(l['at']), l['type'], l.get('unit')) for l in lay['labels']]
doors = [(toloc(d['at']), d['width'], d['kind']) for d in lay['doors']]

facband = OUT.difference(OUT.buffer(-FAC))
wallu = unary_union([ln.buffer(t/2, cap_style=3) for ln,t in walls if t>0])
coreu = unary_union(CORES)
free = OUT.difference(facband).difference(wallu).difference(coreu)
spaces = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]

rooms = []  # (poly, type, unit)
for g in spaces:
    lab = [ (t,u) for p,t,u in labels if g.covers(Point(p)) ]
    if len(lab)!=1:
        print('LABEL PROBLEM', len(lab), g.area, g.bounds)
    t,u = lab[0]
    rooms.append((g,t,u))

fails = []
def check(n, ok, msg=''):
    print(('PASS' if ok else 'FAIL'), n, msg)
    if not ok: fails.append(n)

# 1 programme
targets = {p['unit_index']:(p['rooms'],p['net_area']) for p in data['programme']}
for u,(rc,na) in targets.items():
    rs = [(g,t) for g,t,uu in rooms if uu==u]
    count = sum(1 for g,t in rs if t in ('bedroom','living')) + 0.5*sum(1 for g,t in rs if t=='kitchen')
    area = sum(g.area for g,t in rs if t!='balcony')
    nb = sum(1 for g,t in rs if t=='bathroom'); nk = sum(1 for g,t in rs if t=='kitchen'); nl = sum(1 for g,t in rs if t=='living')
    check(1, count==rc and abs(area-na)<=0.1*na and nb>=1 and nk>=1 and nl>=1, f'u{u} rooms={count} area={area:.1f}/{na} bath={nb}')

# 3 thickness
check(3, all(t<=0.45 for _,t in walls) and FAC<=0.45)

# 4 tiling
covered = unary_union([facband, wallu, coreu] + [g for g,_,_ in rooms]).area
check(4, covered/OUT.area>=0.95, f'{100*covered/OUT.area:.2f}%')

# 5 demising: different units never touch (distance>0 between polys)
ok=True
for (g1,t1,u1),(g2,t2,u2) in itertools.combinations(rooms,2):
    if u1!=u2 and g1.distance(g2)<1e-6: ok=False; print('touch',u1,t1,u2,t2)
check(5, ok)

# door adjacency
def room_at(p):
    for i,(g,t,u) in enumerate(rooms):
        if g.covers(Point(p)): return i
    return None
adj = {i:set() for i in range(len(rooms))}
door_info=[]
for p,w,k in doors:
    # find wall
    best=None
    for ln,t in walls:
        if t>0 and ln.distance(Point(p))<=t/2+0.02:
            best=(ln,t); break
    if best is None:
        print('DOOR NOT ON WALL', p, k); door_info.append((p,w,k,None,None,False,False)); continue
    ln,t = best
    # direction along wall near p
    d = ln.interpolate(ln.project(Point(p)))
    eps=0.05
    pa = ln.interpolate(max(0,ln.project(Point(p))-eps)); pb = ln.interpolate(min(ln.length,ln.project(Point(p))+eps))
    dx,dy = pb.x-pa.x, pb.y-pa.y
    n = math.hypot(dx,dy); nx,ny = -dy/n, dx/n
    off = t/2+0.06
    s1 = room_at((p[0]+nx*off,p[1]+ny*off)); s2 = room_at((p[0]-nx*off,p[1]-ny*off))
    # core side?
    c1 = any(c.covers(Point(p[0]+nx*off,p[1]+ny*off)) for c in CORES)
    c2 = any(c.covers(Point(p[0]-nx*off,p[1]-ny*off)) for c in CORES)
    door_info.append((p,w,k,s1,s2,c1,c2))
    if s1 is not None and s2 is not None:
        adj[s1].add(s2); adj[s2].add(s1)
    # door width within wall extent
    proj = ln.project(Point(p))
    if proj-w/2 < -0.01 or proj+w/2 > ln.length+0.01:
        print('DOOR OVERFLOWS WALL', p, w, proj, ln.length)

# door opening leak check: rooms on both sides constant along whole opening
for p,w,k in doors:
    best=None
    for ln,t in walls:
        if t>0 and ln.distance(Point(p))<=t/2+0.02: best=(ln,t); break
    if best is None: continue
    ln,t=best
    proj=ln.project(Point(p))
    eps=0.05
    pa=ln.interpolate(max(0,proj-eps)); pb=ln.interpolate(min(ln.length,proj+eps))
    dx,dy=pb.x-pa.x,pb.y-pa.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=t/2+0.06
    sides=set()
    for f in (-0.49,-0.25,0,0.25,0.49):
        q=ln.interpolate(proj+f*w)
        s1=room_at((q.x+nx*off,q.y+ny*off)); s2=room_at((q.x-nx*off,q.y-ny*off))
        c1=any(c.covers(Point(q.x+nx*off,q.y+ny*off)) for c in CORES)
        c2=any(c.covers(Point(q.x-nx*off,q.y-ny*off)) for c in CORES)
        sides.add((s1 if not c1 else 'core', s2 if not c2 else 'core'))
    if len(sides)>1:
        print('DOOR LEAK', [round(v,2) for v in p], k, sides)

# 6 entrances
for u in targets:
    ent = [d for d in door_info if d[2]=='entrance' and (d[3] is not None and rooms[d[3]][2]==u or d[4] is not None and rooms[d[4]][2]==u)]
    okc = len(ent)==1
    for d in ent:
        core_side = d[5] or d[6]
        if not core_side: okc=False
    check(6, okc, f'u{u} entrances={len(ent)}')
# 7 widths
check(7, all(w-0.05>=0.90 for p,w,k, *_ in door_info if k=='entrance'))
# 8 room doors
print('INFO 8 min room door clear', min(w-0.05 for p,w,k,*_ in door_info if k=='room'))

# 5 connectivity per unit
for u in targets:
    idxs = [i for i,(g,t,uu) in enumerate(rooms) if uu==u]
    seen={idxs[0]}; stack=[idxs[0]]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in idxs and y not in seen: seen.add(y); stack.append(y)
    check(5, seen==set(idxs), f'u{u} connected {len(seen)}/{len(idxs)}')

# 10 escape length approx: max over room points of (dist to entrance within unit via doors) + 0
# approximate: unit diameter + door path; units small, check bounding diag < 30
for u in targets:
    gs = unary_union([g for g,t,uu in rooms if uu==u])
    b=gs.bounds; diag=math.hypot(b[2]-b[0],b[3]-b[1])
    check(10, diag<30, f'u{u} diag={diag:.1f}')

# 12 room min
for g,t,u in rooms:
    if t in ('bedroom','living'):
        check(12, g.area>=10, f'u{u} {t} {g.area:.2f}')

# facade length per room: boundary within FAC of outline ring
ring = OUT.boundary
def facade_len(g):
    b = g.boundary
    # sample
    n = max(100, int(b.length/0.05))
    tot=0
    for i in range(n):
        p = b.interpolate((i+0.5)/n, normalized=True)
        if ring.distance(p) <= FAC+0.02:
            tot += b.length/n
    return tot

# 13 window wall
for g,t,u in rooms:
    if t in ('bedroom','living'):
        fl = facade_len(g)
        check(13, fl>=1.0, f'u{u} {t} facade={fl:.2f}')

# 14 proportion
def minrect(g):
    r = g.minimum_rotated_rectangle
    xs = list(r.exterior.coords)
    sides = [math.dist(xs[i],xs[i+1]) for i in range(4)]
    return min(sides[:2]), max(sides[:2]), r
for g,t,u in rooms:
    if t in ('bedroom','living'):
        s,l,_ = minrect(g)
        check(14, s>=0.37*l, f'u{u} {t} {s:.2f}/{l:.2f}={s/l:.2f}')

# 15 kitchen area, 16 bath area
for g,t,u in rooms:
    if t=='kitchen': check(15, g.area>=3.2, f'u{u} {g.area:.2f}')
    if t=='bathroom': check(16, g.area>=1.2, f'u{u} {g.area:.2f}')

# 17 angles + direction compliance
def angles(g):
    cs = list(g.exterior.coords)[:-1]
    out=[]
    n=len(cs)
    for i in range(n):
        a,b,c = cs[i-1],cs[i],cs[(i+1)%n]
        v1=(a[0]-b[0],a[1]-b[1]); v2=(c[0]-b[0],c[1]-b[1])
        ang = math.degrees(math.atan2(v1[0]*v2[1]-v1[1]*v2[0], v1[0]*v2[0]+v1[1]*v2[1]))
        # interior angle for CCW polygon: turn... use abs angle between vectors
        dot = v1[0]*v2[0]+v1[1]*v2[1]
        a2 = math.degrees(math.acos(max(-1,min(1,dot/(math.hypot(*v1)*math.hypot(*v2))))))
        out.append(a2)
    return out
badang=[]
for g,t,u in rooms:
    if t in ('bedroom','living','kitchen'):
        for a in angles(g):
            if a<45: badang.append((u,t,round(a,1)))
check(17, not badang, str(badang))
tot=0; good=0
for g,t,u in rooms:
    cs = list(g.exterior.coords)
    for i in range(len(cs)-1):
        p,q = cs[i],cs[i+1]
        L = math.dist(p,q)
        if L<=0.5: continue
        tot+=L
        ang = math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))%90
        if min(ang, 90-ang)<=2: good+=L
check(17, good/tot>=0.732, f'{100*good/tot:.1f}%')

# 18 corridor share
pub = sum(g.area for g,t,u in rooms if t=='corridor' and u is None)
check(18, pub<=0.087*OUT.area, f'{pub:.1f}')

# 19 bathroom width
for u in targets:
    bs = [g for g,t,uu in rooms if uu==u and t=='bathroom']
    g = max(bs, key=lambda g:g.area)
    s,l,_ = minrect(g)
    check(19, s>=1.26, f'u{u} {s:.2f}')

# 20 kitchen fill
for g,t,u in rooms:
    if t=='kitchen':
        s,l,r = minrect(g)
        check(20, g.area/(s*l)>=0.759, f'u{u} {g.area/(s*l):.3f}')

# 21 glazing
for g,t,u in rooms:
    if t in ('bedroom','living'):
        fl = facade_len(g)
        check(21, fl*1.4>=g.area/10, f'u{u} {t} {fl*1.4:.2f} vs {g.area/10:.2f}')

# 22 daylight: sample points, distance to facade portion <=6 with LOS inside room
for g,t,u in rooms:
    if t in ('bedroom','living'):
        # facade portion = room boundary near ring
        b=g.boundary; n=max(200,int(b.length/0.05))
        fpts=[b.interpolate((i+0.5)/n,normalized=True) for i in range(n) if ring.distance(b.interpolate((i+0.5)/n,normalized=True))<=FAC+0.02]
        if not fpts: check(22,False,'no facade'); continue
        fu = unary_union([p.buffer(0.03) for p in fpts])
        minx,miny,maxx,maxy=g.bounds
        inside=0; lit=0
        step=0.25
        x=minx
        while x<maxx:
            y=miny
            while y<maxy:
                p=Point(x,y)
                if g.covers(p):
                    inside+=1
                    if any(p.distance(fp)<=6 and g.covers(LineString([p,fp])) for fp in fpts[::4]):
                        lit+=1
                y+=step
            x+=step
        check(22, lit>=0.5*inside, f'u{u} {t} {100*lit/max(1,inside):.0f}%')

# 24 storeroom
for u in targets:
    sts=[g.area for g,t,uu in rooms if uu==u and t=='storeroom']
    beds=[g.area for g,t,uu in rooms if uu==u and t=='bedroom']
    if sts:
        check(24, max(sts)<=0.72*min(beds), f'u{u} {max(sts):.2f} vs {0.72*min(beds):.2f}')

# 25/26 circulation graph
public = {'living','dining','corridor'}
for u in targets:
    idxs=[i for i,(g,t,uu) in enumerate(rooms) if uu==u]
    ent=[d for d in door_info if d[2]=='entrance' and ((d[3] is not None and rooms[d[3]][2]==u) or (d[4] is not None and rooms[d[4]][2]==u))]
    e = ent[0]
    er = e[3] if (e[3] is not None and rooms[e[3]][2]==u) else e[4]
    ok = rooms[er][1] in public
    check(25, ok, f'u{u} entrance into {rooms[er][1]}')
    # BFS through public rooms only from entrance room
    reach={er}; stack=[er]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in idxs and y not in reach and rooms[y][1] in public:
                reach.add(y); stack.append(y)
    # every non-balcony/storage room must be adjacent to reach (or bath via bedroom w/ public bath)
    pubbath = any(rooms[i][1]=='bathroom' and i in reach or (rooms[i][1]=='bathroom' and any(j in reach for j in adj[i])) for i in idxs)
    for i in idxs:
        t=rooms[i][1]
        if t in ('balcony','storeroom'): continue
        if i in reach: continue
        if any(j in reach for j in adj[i]): continue
        if t=='bathroom' and pubbath and any(rooms[j][1]=='bedroom' for j in adj[i]): continue
        check(25, False, f'u{u} {t} not reachable via public')
    # 26 bedroom entries
    for i in idxs:
        if rooms[i][1]!='bedroom': continue
        for j in adj[i]:
            tj=rooms[j][1]
            if tj in public: continue
            if tj in ('bathroom','storeroom'):
                # must be reached only through this bedroom
                if adj[j] <= {i}: continue
            check(26, False, f'u{u} bedroom door to {tj}')

# 27 kitchen <= largest living
for u in targets:
    ks=[g.area for g,t,uu in rooms if uu==u and t=='kitchen']
    ls=[g.area for g,t,uu in rooms if uu==u and t=='living']
    check(27, max(ks)<=max(ls), f'u{u}')

# 28 kitchen proportion
for i,(g,t,u) in enumerate(rooms):
    if t!='kitchen': continue
    s,l,r = minrect(g)
    # open to living along long side? check zero-thickness adjacency (no wall between)
    open_living=False
    for j,(g2,t2,u2) in enumerate(rooms):
        if u2==u and t2=='living':
            shared = g.boundary.intersection(g2.boundary)
            if shared.length>=0.9*l and wallu.intersection(shared).length<0.1*shared.length:
                open_living=True
    if open_living:
        check(28, s>=1.5, f'u{u} open short={s:.2f}')
    else:
        check(28, l<=2*s, f'u{u} {l:.2f}/{s:.2f}={l/s:.2f}')

# 29 living pinch: rectangle check (all livings near-rectangular)
for g,t,u in rooms:
    if t=='living':
        s,l,r=minrect(g)
        check(29, g.area/(s*l)>0.85, f'u{u} fill {g.area/(s*l):.2f}')

# 30 bath count
for u in targets:
    nb=sum(1 for g,t,uu in rooms if uu==u and t=='bedroom')
    nba=sum(1 for g,t,uu in rooms if uu==u and t=='bathroom')
    check(30, nb<3 or nba>=2, f'u{u} beds={nb} baths={nba}')

# 31 bathroom door facing entrance
for u in targets:
    ent=[d for d in door_info if d[2]=='entrance' and ((d[3] is not None and rooms[d[3]][2]==u) or (d[4] is not None and rooms[d[4]][2]==u))][0]
    p=ent[0]
    ln,t = None,None
    for l2,t2 in walls:
        if t2>0 and l2.distance(Point(p))<=t2/2+0.02: ln,t=l2,t2; break
    proj=ln.project(Point(p)); eps=0.05
    pa=ln.interpolate(max(0,proj-eps)); pb=ln.interpolate(min(ln.length,proj+eps))
    dx,dy=pb.x-pa.x,pb.y-pa.y; n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
    # inward normal: toward unit room
    er = ent[3] if (ent[3] is not None and rooms[ent[3]][2]==u) else ent[4]
    nx,ny=-dy,dx
    c=rooms[er][0].centroid
    if (c.x-p[0])*nx+(c.y-p[1])*ny<0: nx,ny=-nx,-ny
    for d in door_info:
        if d[2]!='room': continue
        sides=[d[3],d[4]]
        if not any(s is not None and rooms[s][2]==u and rooms[s][1]=='bathroom' for s in sides): continue
        q=d[0]
        rel=(q[0]-p[0],q[1]-p[1])
        ahead=rel[0]*nx+rel[1]*ny
        lat=abs(rel[0]*dx+rel[1]*dy)
        if 0<ahead<2 and lat<ent[1]/2+0.3:
            # door direction parallel?
            for l3,t3 in walls:
                if t3>0 and l3.distance(Point(q))<=t3/2+0.02:
                    pr=l3.project(Point(q))
                    qa=l3.interpolate(max(0,pr-eps)); qb=l3.interpolate(min(l3.length,pr+eps))
                    ex,ey=qb.x-qa.x,qb.y-qa.y; m=math.hypot(ex,ey); ex,ey=ex/m,ey/m
                    ang=math.degrees(math.acos(min(1,abs(ex*dx+ey*dy))))
                    if ang<20:
                        check(31, False, f'u{u} bath door faces entrance')
                    break
print()
print('FAILS:', fails if fails else 'none')
