import json, math
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union
from collections import defaultdict

c40, s40 = math.cos(math.radians(40)), math.sin(math.radians(40))
def XY(S, T):
    s, t = S-19.8, T+16.5
    return (round(s40*s + c40*t, 2), round(-c40*s + s40*t, 2))
def STpoly(rects):
    return unary_union([box(s0,t0,s1,t1) for (s0,t0,s1,t1) in rects])
def room_xy(rects):
    p=STpoly(rects)
    return Polygon([XY(*q) for q in p.exterior.coords])

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
cores = []
for core in data['cores']:
    p = core['polygon']
    cores.append(Polygon(p['exterior'], p.get('holes', [])) if isinstance(p, dict) else Polygon(p))
core_union = unary_union(cores)
facade = 0.3
inner = outline.buffer(-facade)

# rooms: rid -> (typ, unit, [rects])
rooms = {}
def room(rid, typ, u, *rects):
    rooms[rid] = (typ, u, list(rects))

# UNIT 0 (81,3.5)
room('u0bed1','bedroom',0,(0.02,0.10,3.60,4.60))
room('u0bed2','bedroom',0,(0.02,9.00,3.60,13.62))
room('u0liv','living',0,(0.02,4.60,3.60,9.00))
room('u0cor','corridor',0,(3.60,2.60,4.78,10.80),(3.60,6.00,6.48,7.20))
room('u0kit','kitchen',0,(3.60,0.10,6.48,2.60),(6.48,0.10,7.83,1.50))
room('u0bath','bathroom',0,(4.78,2.60,6.48,6.00))
room('u0bath2','bathroom',0,(4.78,7.20,6.48,9.20))
room('u0store','storeroom',0,(4.78,9.20,6.48,12.12))
room('u0store2','storeroom',0,(3.60,12.12,6.48,13.62))
# UNIT 2 (99,4.5)
room('u2bed1','bedroom',2,(7.83,0.10,11.20,5.00))
room('u2bath','bathroom',2,(11.20,2.60,13.00,5.00))
room('u2store','storeroom',2,(11.20,0.10,13.00,2.60))
room('u2bed2','bedroom',2,(13.00,0.10,15.50,5.00))
room('u2liv','living',2,(15.50,2.00,21.43,6.50))
room('u2kit','kitchen',2,(15.50,0.10,21.43,2.00))
room('u2bed3','bedroom',2,(21.43,0.10,24.23,5.00))
room('u2store3','storeroom',2,(21.43,5.00,24.23,6.50))
room('u2bath2','bathroom',2,(24.23,3.00,25.88,6.50))
room('u2store2','storeroom',2,(24.23,0.10,25.88,3.00))
room('u2cor','corridor',2,(7.83,5.00,16.30,6.50))
# UNIT 3 (83,3.5)
room('u3bed1','bedroom',3,(10.54,9.83,14.74,13.62))
room('u3bed2','bedroom',3,(14.74,9.83,18.94,13.62))
room('u3liv','living',3,(19.09,8.63,23.14,13.62))
room('u3kit','kitchen',3,(19.09,6.50,23.14,8.63))
room('u3bath','bathroom',3,(10.54,6.50,12.70,8.63))
room('u3store','storeroom',3,(12.70,6.76,15.00,8.63))
room('u3wc','bathroom',3,(15.00,6.76,17.15,8.63))
room('u3store2','storeroom',3,(17.32,6.50,19.09,8.33))
room('u3cor','corridor',3,(10.54,8.63,19.09,9.83))
room('u3store3','storeroom',3,(23.14,6.50,25.88,8.65))
# UNIT 1 (99,4.5)
room('u1bed1','bedroom',1,(30.10,0.10,33.64,4.60),(29.00,0.10,30.10,2.00))
room('u1bed2','bedroom',1,(30.10,9.00,33.64,13.62),(29.00,12.00,30.10,13.62))
room('u1liv','living',1,(29.00,4.60,33.64,9.00))
room('u1corA','corridor',1,(29.00,2.00,30.10,4.60))
room('u1corB','corridor',1,(29.00,9.00,30.10,12.00),(25.88,10.00,29.00,10.80))
room('u1bed3','bedroom',1,(25.88,0.10,29.00,4.60))
room('u1kit','kitchen',1,(25.88,4.60,29.00,6.90))
room('u1bath','bathroom',1,(25.88,6.90,29.00,10.00))
room('u1bath2','bathroom',1,(25.88,10.80,29.00,13.62))
# PUBLIC
room('pub1','corridor',None,(6.48,1.50,7.83,13.62))
room('pub2','corridor',None,(7.83,6.50,10.54,8.68))

BAL = {
 'b0':(0,[(2.83,-2.05,6.23,0.10)]),
 'b2a':(2,[(11.76,-2.05,15.18,0.10)]),
 'b2b':(2,[(18.38,-2.05,21.80,0.10)]),
 'b1':(1,[(27.34,-2.05,30.75,0.10)]),
 'b3a':(3,[(11.60,13.62,13.76,15.14)]),
 'b3b':(3,[(15.73,13.62,17.86,15.14)]),
 'b3c':(3,[(19.83,13.62,21.95,15.14)]),
}
for rid,(u,rects) in BAL.items():
    room(rid,'balcony',u,*rects)

# open connections: pairs of rids that share a zero-thickness boundary
OPEN_PAIRS = {frozenset(['u2kit','u2liv']), frozenset(['u3kit','u3liv']),
              frozenset(['u2liv','u2cor']), frozenset(['u3liv','u3cor']),
              frozenset(['u1kit','u1liv']), frozenset(['u1corA','u1liv']),
              frozenset(['u1corB','u1liv']), frozenset(['pub1','pub2'])}

# ---- collect boundary edges per room polygon ----
def poly_edges(poly):
    segs=[]
    def ring(coords):
        for i in range(len(coords)-1):
            a,b=coords[i],coords[i+1]
            if abs(a[0]-b[0])<1e-6 or abs(a[1]-b[1])<1e-6:
                segs.append((a,b))
    ring(list(poly.exterior.coords))
    for h in poly.interiors: ring(list(h.coords))
    return segs

# global vertex set for splitting segments at T-junctions
V=set()
for rid,(typ,u,rects) in rooms.items():
    for (s0,t0,s1,t1) in rects:
        for v in [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]: V.add((round(v[0],3),round(v[1],3)))
for core in cores:
    for v in core.exterior.coords: V.add((round(v[0],3),round(v[1],3)))
V=list(V)
def split_seg(a,b):
    ax,ay=a; bx,by=b
    pts=[]
    for (vx,vy) in V:
        if abs(ax-bx)<1e-6:  # vertical
            if abs(vx-ax)<1e-6 and min(ay,by)+1e-6<vy<max(ay,by)-1e-6:
                pts.append((vx,vy))
        elif abs(ay-by)<1e-6:  # horizontal
            if abs(vy-ay)<1e-6 and min(ax,bx)+1e-6<vx<max(ax,bx)-1e-6:
                pts.append((vx,vy))
    if abs(ax-bx)<1e-6:
        chain=sorted([a]+pts+[b],key=lambda p:p[1])
    else:
        chain=sorted([a]+pts+[b],key=lambda p:p[0])
    return [(chain[i],chain[i+1]) for i in range(len(chain)-1)]

edge_map=defaultdict(set)   # key -> set of rids
edge_geom={}
for rid,(typ,u,rects) in rooms.items():
    p=STpoly(rects)
    for a,b in poly_edges(p):
        for (sa,sb) in split_seg(a,b):
            key=tuple(sorted([(round(sa[0],3),round(sa[1],3)),(round(sb[0],3),round(sb[1],3))]))
            edge_map[key].add(rid)
            edge_geom[key]=(sa,sb)

def on_facade(a,b):
    mid=XY((a[0]+b[0])/2,(a[1]+b[1])/2)
    return not inner.contains(Point(mid))

walls=[]
shared=[]
for key,rids in edge_map.items():
    a,b=edge_geom[key]
    if on_facade(a,b): continue
    if len(rids)==1:
        rid0=list(rids)[0]
        if rooms[rid0][1] is None:
            th=0.0   # public corridor open to core/exterior
        else:
            th=0.12
        walls.append((a,b,th))
        continue
    rl=list(rids)
    us=set(rooms[r][1] for r in rl)
    ts=set(rooms[r][0] for r in rl)
    pair=frozenset(rl)
    if 'balcony' in ts:
        th=0.3
    elif pair in OPEN_PAIRS:
        th=0.0
    elif us=={None}:
        th=0.0
    elif None in us and len(us)>1:
        th=0.15
    elif len(us)>1:
        th=0.2
    else:
        th=0.12
    walls.append((a,b,th))
    if len(rids)==2 and len(us)==1 and None not in us and th>0:
        shared.append((a,b,th,rl))

# core ring walls (only cores inside units; staircases walled by room edges)
unit_polys=[room_xy(rects) for rid,(typ,u,rects) in rooms.items() if u is not None and typ!='balcony']
for core,cd in zip(cores,data['cores']):
    if cd['type']=='staircase': continue
    if any(core.intersects(up) for up in unit_polys):
        walls.append(('RING', list(core.exterior.coords), 0.12))

# ---- merge collinear touching wall fragments into continuous walls ----
def merge_walls(walls):
    rings=[w for w in walls if w[0]=='RING']
    segs=[w for w in walls if w[0]!='RING']
    groups=defaultdict(list)
    for (a,b,th) in segs:
        if abs(a[0]-b[0])<1e-6:
            groups[('V',round(a[0],3),th)].append((min(a[1],b[1]),max(a[1],b[1]),a[0]))
        elif abs(a[1]-b[1])<1e-6:
            groups[('H',round(a[1],3),th)].append((min(a[0],b[0]),max(a[0],b[0]),a[1]))
    out=list(rings)
    for (kind,c,th),ivs in groups.items():
        ivs.sort()
        merged=[]
        for lo,hi,fix in ivs:
            if merged and lo<=merged[-1][1]+0.02:
                merged[-1]=(merged[-1][0],max(merged[-1][1],hi))
            else:
                merged.append((lo,hi))
        for lo,hi in merged:
            if kind=='V': out.append(((c,lo),(c,hi),th))
            else: out.append(((lo,c),(hi,c),th))
    return out
walls=merge_walls(walls)

# ---- doors ----
doors=[]
def door(S,T,w,k): doors.append((S,T,w,k))
ROOM_DOORS=[
 (3.60,3.00),(4.20,2.60),(4.78,3.30),(3.60,6.60),(4.78,8.00),(4.78,10.50),
 (3.60,10.50),(3.60,12.80),
 (9.50,5.00),(12.10,5.00),(15.50,3.50),(21.43,3.50),(13.00,1.50),
 (24.23,4.00),(24.23,1.50),(22.80,5.00),
 (12.60,9.83),(16.80,9.83),(11.50,8.63),(13.70,8.63),(16.00,8.63),
 (19.09,7.40),(23.14,7.50),
 (29.50,2.00),(29.00,2.30),(29.50,12.00),(27.50,10.00),(29.00,11.50),
]
for (S,T) in ROOM_DOORS: door(S,T,0.9,'room')
# entrances
door(6.48,6.60,1.0,'entrance')
door(7.83,5.70,1.0,'entrance')
door(10.54,9.20,1.0,'entrance')
door(25.88,10.40,1.0,'entrance')
# balcony doors (on mouth walls)
door(3.00,0.10,1.2,'room')
door(5.50,0.10,1.2,'room')
door(14.00,0.10,1.2,'room')
door(21.60,0.10,1.2,'room')
door(20.00,0.10,1.2,'room')
door(28.00,0.10,1.2,'room')
door(29.50,0.10,1.2,'room')
door(12.70,13.62,1.2,'room')
door(16.80,13.62,1.2,'room')
door(20.90,13.62,1.2,'room')

# ---- wall buffers (for safe label placement + approx areas) ----
wallbuf=[]
for (a,b,th) in walls:
    if th<=0: continue
    if a=='RING': wallbuf.append(LineString([XY(*p) for p in b]).buffer(th/2))
    else: wallbuf.append(LineString([XY(*a),XY(*b)]).buffer(th/2))
wb=unary_union(wallbuf)
facade_band = outline.difference(inner)

def room_xy(rects):
    p=STpoly(rects)
    return Polygon([XY(*q) for q in p.exterior.coords])

# ---- output ----
ow=[]
for (a,b,th) in walls:
    if a=='RING':
        ow.append({"path":[XY(*p) for p in b],"thickness":th})
    else:
        ow.append({"path":[XY(*a),XY(*b)],"thickness":th})
labels=[]
for rid,(typ,u,rects) in rooms.items():
    pp=room_xy(rects)
    safe=pp.difference(wb.buffer(0.03)).difference(core_union).difference(facade_band)
    cands=[]
    if not safe.is_empty:
        cands.append(safe.representative_point())
        cands.append(safe.centroid)
    # grid candidates inside the room
    minx,miny,maxx,maxy=pp.bounds
    for fx in (0.5,0.35,0.65,0.25,0.75):
        for fy in (0.5,0.35,0.65,0.25,0.75):
            cands.append(Point(minx+fx*(maxx-minx),miny+fy*(maxy-miny)))
    chosen=None
    for c in cands:
        if pp.contains(c) and not wb.buffer(0.02).contains(c) and not core_union.contains(c) and not facade_band.contains(c):
            chosen=c; break
    if chosen is None: chosen=pp.representative_point()
    l={"at":[round(chosen.x,2),round(chosen.y,2)],"type":typ}
    if u is not None: l["unit"]=u
    labels.append(l)
od=[{"at":XY(S,T),"width":w,"kind":k} for (S,T,w,k) in doors]
json.dump({"facade":facade,"walls":ow,"labels":labels,"doors":od}, open('/home/agent/work/layout.json','w'))

net=defaultdict(float)
for rid,(typ,u,rects) in rooms.items():
    if u is None or typ=='balcony': continue
    pp=room_xy(rects).intersection(inner).difference(core_union).difference(wb)
    net[u]+=pp.area
print("approx net:", {u:round(v,1) for u,v in sorted(net.items())}, "targets 0:81 1:99 2:99 3:83")
print("walls",len(ow),"labels",len(labels),"doors",len(od))
