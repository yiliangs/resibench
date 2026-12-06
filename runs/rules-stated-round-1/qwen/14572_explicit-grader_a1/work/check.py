import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box, MultiPoint
from shapely.ops import unary_union, polygonize
from shapely.affinity import rotate
from shapely import strtree

D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]
PLATE = OUT.area
F = L['facade']
TH = 4.4

def derot(g):
    return rotate(g, -TH, origin=(0,0))

interior = OUT.buffer(-F, join_style=2)
facade_band = OUT.difference(interior)

wall_polys = []
wall_segs = []
for w in L['walls']:
    ls = LineString(w['path'])
    t = w['thickness']
    wall_segs.append((ls, t))
    if t > 0:
        wall_polys.append(ls.buffer(t/2, cap_style=2, join_style=2))
    else:
        wall_polys.append(ls.buffer(0.002, cap_style=2, join_style=2))
WU = unary_union(wall_polys)

free = interior.difference(unary_union(CORES)).difference(WU)
comps = []
for g in (free.geoms if free.geom_type in ('MultiPolygon','GeometryCollection') else [free]):
    if g.geom_type == 'Polygon' and g.area > 0.02:
        comps.append(g)

rooms = []
unlabeled = []
for c in comps:
    hit = None
    for lab in L['labels']:
        if c.contains(Point(lab['at'])):
            hit = lab; break
    if hit is None:
        unlabeled.append(c)
    else:
        rooms.append({'poly': c, 'type': hit['type'], 'unit': hit.get('unit'), 'area': c.area, 'at': hit['at']})

print('=== spaces ===')
for r in sorted(rooms, key=lambda r: (r['unit'] is None, r['unit'] if r['unit'] is not None else -1, r['type'])):
    b = derot(r['poly']).bounds
    print(f"  u{r['unit']} {r['type']:9s} {r['area']:6.2f}  rotbox=({b[0]:.2f},{b[1]:.2f})-({b[2]:.2f},{b[3]:.2f})")
print('unlabeled pieces:', [(round(u.area,2), [round(v,2) for v in derot(u).bounds]) for u in unlabeled])

# ---- coverage
door_polys = []
for d in L['doors']:
    p = Point(d['at'])
    best = None
    for ls, t in wall_segs:
        dd = ls.distance(p)
        if dd < max(t/2, 0.05) + 0.06:
            if best is None or dd < best[0]:
                best = (dd, ls, t)
    if best is None:
        print('  !! door not on wall', d); continue
    ls, t = best[1], best[2]
    # direction of wall at door
    coords = list(ls.coords)
    seg = min(zip(coords, coords[1:]), key=lambda ab: LineString(ab).distance(p))
    dx, dy = seg[1][0]-seg[0][0], seg[1][1]-seg[0][1]
    n = math.hypot(dx,dy); dx,dy = dx/n, dy/n
    w = d['width']; th = max(t, 0.1)
    cx, cy = p.x, p.y
    pts = [(cx+dx*w/2+dy*th/2, cy+dy*w/2-dx*th/2), (cx+dx*w/2-dy*th/2, cy+dy*w/2+dx*th/2),
           (cx-dx*w/2-dy*th/2, cy-dy*w/2+dx*th/2), (cx-dx*w/2+dy*th/2, cy-dy*w/2-dx*th/2)]
    door_polys.append(Polygon(pts))

cov = unary_union([facade_band] + [r['poly'] for r in rooms] + CORES + wall_polys + door_polys)
cov_area = cov.intersection(OUT).area
print(f'coverage {cov_area/PLATE*100:.2f}%   unused {PLATE-cov_area:.2f} m2')

# ---- programme
print('=== programme ===')
prog = {p['unit_index']: p for p in D['programme']}
for u in sorted(prog):
    rs = [r for r in rooms if r['unit'] == u]
    net = sum(r['area'] for r in rs if r['type'] != 'balcony')
    nb = sum(1 for r in rs if r['type'] == 'bedroom')
    nl = sum(1 for r in rs if r['type'] == 'living')
    nk = sum(1 for r in rs if r['type'] == 'kitchen')
    nba = sum(1 for r in rs if r['type'] == 'bathroom')
    cnt = nb + nl + 0.5*nk
    tgt = prog[u]['net_area']
    ok = abs(net-tgt) <= 0.1*tgt + 1e-9
    print(f"  unit {u}: rooms {cnt} (want {prog[u]['rooms']}) net {net:.2f} (want {tgt}, {100*(net-tgt)/tgt:+.1f}%) {'OK' if ok else 'FAIL'} bed{nb} liv{nl} kit{nk} bath{nba}")

def minrect(p):
    r = p.minimum_rotated_rectangle
    cs = list(r.exterior.coords)
    e = [math.hypot(cs[i+1][0]-cs[i][0], cs[i+1][1]-cs[i][1]) for i in range(4)]
    return min(e[0],e[1]), max(e[0],e[1]), r.area

print('=== room shape rules ===')
for r in rooms:
    if r['type'] in ('bedroom','living'):
        s,l,ra = minrect(r['poly'])
        msgs = []
        if r['area'] < 10: msgs.append('AREA<10')
        if s < 0.37*l: msgs.append(f'PROPORTION {s/l:.3f}')
        if msgs: print(f"  u{r['unit']} {r['type']} {r['area']:.2f}: {' '.join(msgs)}")
    if r['type'] == 'kitchen':
        s,l,ra = minrect(r['poly'])
        msgs = []
        if r['area'] < 3.2: msgs.append('AREA<3.2')
        if r['area']/ra < 0.759: msgs.append(f'FILL {r["area"]/ra:.3f}')
        if l > 2*s: msgs.append(f'RATIO {l/s:.3f}')
        if msgs: print(f"  u{r['unit']} kitchen {r['area']:.2f}: {' '.join(msgs)}")
    if r['type'] == 'bathroom':
        s,l,ra = minrect(r['poly'])
        if r['area'] < 1.2: print(f"  u{r['unit']} bath {r['area']:.2f} AREA<1.2")
for u in sorted(prog):
    bs = [r for r in rooms if r['unit']==u and r['type']=='bathroom']
    if bs:
        big = max(bs, key=lambda r: r['area'])
        s,l,_ = minrect(big['poly'])
        if s < 1.26: print(f"  u{u} largest bath short side {s:.3f} <1.26")
    beds = [r for r in rooms if r['unit']==u and r['type']=='bedroom']
    sts = [r for r in rooms if r['unit']==u and r['type']=='storeroom']
    if beds and sts:
        if max(s['area'] for s in sts) > 0.72*min(b['area'] for b in beds):
            print(f"  u{u} storeroom too big")
    if len(beds) >= 3 and len(bs) < 2:
        print(f"  u{u} needs 2 bathrooms")
    livs = [r for r in rooms if r['unit']==u and r['type']=='living']
    kits = [r for r in rooms if r['unit']==u and r['type']=='kitchen']
    if livs and kits and max(k['area'] for k in kits) > max(l['area'] for l in livs):
        print(f"  u{u} kitchen bigger than living")

# ---- corridor share
pub = [r for r in rooms if r['unit'] is None and r['type']=='corridor']
pa = sum(r['area'] for r in pub)
print(f'public corridor {pa:.2f} m2 = {pa/PLATE*100:.2f}% (max 8.7)')

# ---- facade / glazing / daylight
print('=== facade ===')
outline_b = OUT.boundary
for r in rooms:
    if r['type'] not in ('bedroom','living'): continue
    own_balc = [b['poly'] for b in rooms if b['unit']==r['unit'] and b['type']=='balcony']
    edges = []
    cs = list(r['poly'].exterior.coords)
    for a,b in zip(cs, cs[1:]):
        seg = LineString([a,b])
        if seg.length < 0.05: continue
        if outline_b.distance(seg) < F + 0.02 and seg.distance(interior.boundary) < 0.05:
            edges.append(seg)
        elif any(bb.boundary.distance(seg) < 0.16 and bb.distance(seg) < 0.16 for bb in own_balc):
            edges.append(seg)
    fl = sum(s.length for s in edges)
    msgs = []
    if fl < 1.0: msgs.append(f'FACADE {fl:.2f}<1')
    if fl*1.4 < r['area']/10: msgs.append(f'GLAZING {fl*1.4:.2f}<{r["area"]/10:.2f}')
    # daylight: grid sample
    if edges:
        fu = unary_union(edges)
        minx,miny,maxx,maxy = r['poly'].bounds
        step = 0.25; tot=0; good=0
        x = minx+step/2
        while x < maxx:
            y = miny+step/2
            while y < maxy:
                p = Point(x,y)
                if r['poly'].contains(p):
                    tot += 1
                    # nearest point on facade
                    np = fu.interpolate(fu.project(p))
                    if p.distance(np) <= 6.0 and r['poly'].covers(LineString([p, np])):
                        good += 1
                y += step
            x += step
        if tot and good/tot < 0.5: msgs.append(f'DAYLIGHT {good/tot:.2f}')
    if msgs: print(f"  u{r['unit']} {r['type']} {r['area']:.2f}: {' '.join(msgs)}")

# ---- angle regularity
print('=== angles / directions ===')
def angles(p):
    cs = list(p.exterior.coords)[:-1]
    n = len(cs); out=[]
    for i in range(n):
        a,b,c = Point(cs[i-1]), Point(cs[i]), Point(cs[(i+1)%n])
        v1 = (a.x-b.x, a.y-b.y); v2 = (c.x-b.x, c.y-b.y)
        ang = math.degrees(math.atan2(v1[0]*v2[1]-v1[1]*v2[0], v1[0]*v2[0]+v1[1]*v2[1]))
        # interior angle for CCW ring
        ang = -ang
        if ang < 0: ang += 360
        out.append(ang)
    return out
for r in rooms:
    if r['type'] in ('bedroom','living','kitchen') and r['unit'] is not None:
        aa = angles(r['poly'])
        if min(aa) < 45: print(f"  u{r['unit']} {r['type']} min angle {min(aa):.1f}")
# main direction
edges=[]
cs = list(OUT.exterior.coords)
for a,b in zip(cs,cs[1:]):
    edges.append((math.hypot(b[0]-a[0],b[1]-a[1]), math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90))
tot = sum(e[0] for e in edges)
cands = []
for l,a in edges:
    w = sum(l2 for l2,a2 in edges if min(abs(a2-a), 90-abs(a2-a)) <= 5)
    if w >= 0.1*tot:
        cands.append(a)
print('main dir candidates', sorted(set(round(c,2) for c in cands)))
good=0; total=0
for r in rooms:
    if r['unit'] is None: continue
    cs = list(r['poly'].exterior.coords)
    for a,b in zip(cs,cs[1:]):
        l = math.hypot(b[0]-a[0],b[1]-a[1])
        if l <= 0.5: continue
        total += l
        a2 = math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
        d = min(min(abs(a2-m), 90-abs(a2-m)) for m in cands)
        if d <= 2: good += l
print(f'aligned edges {good/total*100:.1f}% (need 73.2)')

# ---- doors / connectivity
print('=== doors ===')
def room_at(p):
    for r in rooms:
        if r['poly'].contains(p): return r
    return None
conn = []
for d in L['doors']:
    p = Point(d['at'])
    best=None
    for ls,t in wall_segs:
        dd = ls.distance(p)
        if dd < max(t/2,0.05)+0.06 and (best is None or dd<best[0]): best=(dd,ls,t)
    if best is None:
        print('  door off wall', d); continue
    ls,t = best[1],best[2]
    coords=list(ls.coords)
    seg = min(zip(coords,coords[1:]), key=lambda ab: LineString(ab).distance(p))
    dx,dy = seg[1][0]-seg[0][0], seg[1][1]-seg[0][1]
    n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
    off = max(t/2,0.05)+0.12
    r1 = room_at(Point(p.x+dy*off, p.y-dx*off))
    r2_ = room_at(Point(p.x-dy*off, p.y+dx*off))
    def nm(r): return f"u{r['unit']}:{r['type']}" if r else 'NONE'
    conn.append((d, r1, r2_, (dx,dy)))
    print(f"  {d['kind']:8s} {d['width']} ({p.x:.2f},{p.y:.2f})  {nm(r1)} <-> {nm(r2_)}")
# ---- demising
print('=== demising ===')
for i in range(len(rooms)):
    for j in range(i+1, len(rooms)):
        a,b = rooms[i], rooms[j]
        ua, ub = a['unit'], b['unit']
        if ua == ub and ua is not None: continue
        d = a['poly'].distance(b['poly'])
        if d < 0.02:
            print(f"  TOUCH u{ua}:{a['type']} / u{ub}:{b['type']} d={d:.3f}")
for r in rooms:
    if r['unit'] is None: continue
    for c in CORES:
        if r['poly'].distance(c) < 0.02:
            print(f"  TOUCH CORE u{r['unit']}:{r['type']}")

# ---- connectivity graph
import collections
adj = collections.defaultdict(set)
for k,(d, r1, r2_, dirv) in enumerate(conn):
    if r1 is not None and r2_ is not None:
        adj[id(r1)].add((id(r2_), k)); adj[id(r2_)].add((id(r1), k))
byid = {id(r): r for r in rooms}
print('=== unit connectivity / circulation ===')
PUB = ('corridor','living','dining')
for u in sorted(prog):
    rs = [r for r in rooms if r['unit']==u]
    seen = {id(rs[0])}; stack=[id(rs[0])]
    while stack:
        x = stack.pop()
        for y,_ in adj[x]:
            if y in byid and byid[y]['unit']==u and y not in seen:
                seen.add(y); stack.append(y)
    if len(seen) != len(rs):
        print(f"  unit {u} DISCONNECTED: {[byid[id(r)]['type'] for r in rs if id(r) not in seen]}")
    ent = [(d,r1,r2_) for d,r1,r2_,_dv in conn if d['kind']=='entrance' and u in (r1['unit'] if r1 else None, r2_['unit'] if r2_ else None)]
    if len(ent)!=1: print(f"  unit {u} entrance count {len(ent)}")
    else:
        d,r1,r2_ = ent[0]
        inside = r1 if (r1 and r1['unit']==u) else r2_
        if inside['type'] not in PUB: print(f"  unit {u} entrance opens into {inside['type']} (not public)")
        # BFS through public rooms only
        pubseen = {id(inside)}; stack=[id(inside)]
        while stack:
            x = stack.pop()
            if byid[x]['type'] not in PUB: continue
            for y,_ in adj[x]:
                if y in byid and byid[y]['unit']==u and y not in pubseen:
                    pubseen.add(y); stack.append(y)
        # bathrooms via bedroom/bath allowed if one bath public
        bathpub = any(byid[i]['type']=='bathroom' for i in pubseen)
        for r in rs:
            if r['type'] in ('balcony','storeroom'): continue
            if id(r) in pubseen: continue
            if r['type']=='bathroom' and bathpub:
                # reachable via bedroom or bathroom chain?
                ok=False
                for y,_ in adj[id(r)]:
                    ry=byid[y]
                    if ry['type'] in ('bedroom','bathroom') and id(ry) in pubseen: ok=True
                    if ry['type']=='bathroom':
                        for z,_ in adj[y]:
                            if byid[z]['type']=='bedroom' and id(byid[z]) in pubseen: ok=True
                if ok: continue
            print(f"  unit {u} room {r['type']} not reached through public rooms")
        # bedroom entry rule 26
        for r in rs:
            if r['type']!='bedroom': continue
            for y,_ in adj[id(r)]:
                ry = byid[y]
                if ry['type'] in PUB or ry['type']=='balcony': continue
                if ry['type'] in ('bathroom','storeroom'):
                    others = [byid[z]['type'] for z,_ in adj[y] if z!=id(r)]
                    if all(t==r['type'] for t in others) or len(others)==0: continue
                    if ry['type']=='storeroom' and all(t in ('bedroom',) for t in others): continue
                print(f"  unit {u} bedroom door leads to {ry['type']}")

# ---- corridor width / escape
print('=== corridor route ===')
pubpoly = unary_union([r['poly'] for r in rooms if r['unit'] is None])
er = pubpoly.buffer(-0.6, join_style=2)
parts = list(er.geoms) if er.geom_type=='MultiPolygon' else [er]
print('  eroded corridor parts:', [round(p.area,2) for p in parts])
stair = CORES[1]
for d,r1,r2_,dirv in conn:
    if d['kind']!='entrance': continue
    p = Point(d['at'])
    # corridor side point
    cside = r1 if (r1 and r1['unit'] is None) else r2_
    if cside is None: print('  entrance without corridor side'); continue
    cp = cside['poly'].representative_point()
    near = p.buffer(0.7).intersection(cside['poly'])
    hit = [i for i,pp in enumerate(parts) if pp.distance(p) < 0.75]
    print(f"  entrance ({p.x:.2f},{p.y:.2f}) eroded-part {hit}")
# stair door proximity to eroded corridor
sd = [d for d in L['doors'] if d['kind']=='room' and stair.distance(Point(d['at']))<0.3]
for d in sd:
    p=Point(d['at'])
    hit=[i for i,pp in enumerate(parts) if pp.distance(p)<0.8]
    print('  stair door eroded-part', hit)

# ---- living pinch (rule 29)
print('=== living pinch ===')
for r in rooms:
    if r['type']!='living': continue
    core = r['poly'].buffer(-0.75, join_style=2)
    if core.is_empty:
        print(f"  u{r['unit']} living: no 1.5 disc fits"); continue
    cover = core.buffer(0.75, join_style=2).intersection(r['poly'])
    gs = list(cover.geoms) if cover.geom_type=='MultiPolygon' else [cover]
    big = [g.area for g in gs if g.area>=4]
    if len(big)>1: print(f"  u{r['unit']} living pinched: {[round(a,1) for a in big]}")

# ---- bathroom door facing entrance (rule 31)
print('=== bath door facing ===')
for u in sorted(prog):
    ent = [(d,r1,r2_,dv) for d,r1,r2_,dv in conn if d['kind']=='entrance' and u in (r1['unit'] if r1 else None, r2_['unit'] if r2_ else None)]
    if not ent: continue
    d,r1,r2_,dv = ent[0]
    p = Point(d['at'])
    inside = r1 if (r1 and r1['unit']==u) else r2_
    inward = dv  # wall direction; determine inward normal
    nx,ny = dv[1],-dv[0]
    if not inside['poly'].contains(Point(p.x+nx*0.3,p.y+ny*0.3)): nx,ny=-nx,-ny
    for d2,ra,rb,_ in conn:
        if d2['kind']!='room': continue
        for r in (ra,rb):
            if r is None or r['unit']!=u or r['type']!='bathroom': continue
            q = Point(d2['at'])
            v = (q.x-p.x, q.y-p.y)
            along = v[0]*nx+v[1]*ny
            perp = abs(v[0]*(-ny)+v[1]*nx)
            if 0 < along < 2 and perp < d['width']/2+0.3:
                # door direction parallel?
                cs=list(r['poly'].exterior.coords)
                par = False
                for a,b in zip(cs,cs[1:]):
                    seg=LineString([a,b])
                    if seg.distance(q)<0.15:
                        ex,ey=b[0]-a[0],b[1]-a[1]; n=math.hypot(ex,ey)
                        cosang=abs(ex/n*dv[0]+ey/n*dv[1])
                        if cosang>math.cos(math.radians(20)): par=True
                if par: print(f"  unit {u} bath door faces entrance (along {along:.2f} perp {perp:.2f})")
            break
print('=== done ===')
