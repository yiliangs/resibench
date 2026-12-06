import json, math
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union, transform

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
O=(0.0,8.6); dx,dy=14.9,11.3; L=math.hypot(dx,dy)
u=(dx/L,dy/L); n=(u[1],-u[0])
def st(p):
    vx,vy=p[0]-O[0],p[1]-O[1]; return (vx*u[0]+vy*u[1],vx*n[0]+vy*n[1])
def xy(s,t):
    return (O[0]+s*u[0]+t*n[0], O[1]+s*u[1]+t*n[1])
def to_st(g): return transform(lambda x,y,z=None: st((x,y)), g)
def to_xy(g): return transform(lambda x,y,z=None: xy(x,y), g)

FACADE=0.2
inner_st = to_st(outline.buffer(-FACADE, join_style=2))
cores_st = [to_st(Polygon(c['polygon'])) for c in data['cores']]

W=[]; LB=[]; DR=[]
def wall(s0,t0,s1,t1,th): W.append((s0,t0,s1,t1,th))
def lab(s,t,ty,un=None): LB.append((s,t,ty,un))
def door(s,t,w,k): DR.append((s,t,w,k))

S0=8.446; S1=11.5; SM=18.6; S2=25.62; S3=28.612
Tmin=-1.0; Tmax=15.0; SA=-1.0; SB=38.5

ring1 = cores_st[0].buffer(0.1, join_style=2)
ring2 = cores_st[1].buffer(0.1, join_style=2)
ring_edges=[]
for ring in (ring1,ring2):
    cs=list(ring.exterior.coords)
    for a,b in zip(cs[:-1],cs[1:]):
        ring_edges.append((a[0],a[1],b[0],b[1],0.2))

# demising boundaries
for s in (S0,S1,SM,S2,S3): wall(s,Tmin,s,Tmax,0.15)

# ---------- UNIT 0 (4.5) ----------
wall(SA,4.6,S0,4.6,0.10)      # hall NW
wall(SA,6.5,S0,6.5,0.10)      # hall SE
wall(4.2,Tmin,4.2,4.6,0.10)   # bed1|bed2
wall(6.8,Tmin,6.8,4.6,0.10)   # bed2|bath
wall(5.0,6.2,5.0,Tmax,0.10)   # living|kitchen/bed3
wall(5.0,8.7,S0,8.7,0.10)     # kitchen|bed3
lab(2.1,2.3,'bedroom',0)
lab(5.5,2.3,'bedroom',0)
lab(7.6,2.3,'bathroom',0)
lab(2.5,8.5,'living',0)
lab(6.7,10.7,'bedroom',0)
lab(6.7,7.45,'kitchen',0)
lab(4.0,5.4,'corridor',0)
door(2.1,4.6,0.8,'room')
door(5.5,4.6,0.8,'room')
door(7.6,4.6,0.7,'room')
door(2.5,6.5,0.8,'room')
door(6.7,6.5,0.8,'room')
door(5.0,9.7,0.8,'room')
door(S0,6.0,0.9,'entrance')

# ---------- UNIT 1 (3.5) ----------
wall(S1,4.5,SM,4.5,0.10)
wall(S1,5.7,SM,5.7,0.10)
wall(15.0,Tmin,15.0,4.5,0.10)
wall(16.2,Tmin,16.2,4.5,0.10)
wall(14.2,5.7,14.2,Tmax,0.10)
lab(13.2,2.2,'living',1)
lab(15.6,2.2,'bathroom',1)
lab(17.4,2.2,'bedroom',1)
lab(12.8,9.0,'kitchen',1)
lab(16.4,8.0,'bedroom',1)
lab(15.0,5.1,'corridor',1)
door(S1,5.1,0.95,'entrance')
door(13.2,4.5,0.8,'room')
door(15.6,4.5,0.7,'room')
door(17.4,4.5,0.8,'room')
door(12.8,5.7,0.8,'room')
door(16.4,5.7,0.8,'room')

# ---------- UNIT 3 (3.5) ----------
wall(SM,6.0,S2,6.0,0.10)
wall(SM,7.2,S2,7.2,0.10)
wall(21.9,Tmin,21.9,6.0,0.10)
wall(23.2,Tmin,23.2,6.0,0.10)
wall(22.0,7.2,22.0,Tmax,0.10)
lab(20.2,3.8,'living',3)
lab(22.55,3.8,'bathroom',3)
lab(24.3,3.8,'bedroom',3)
lab(20.3,10.0,'kitchen',3)
lab(23.7,10.0,'bedroom',3)
lab(22.0,6.6,'corridor',3)
door(S2,6.6,0.95,'entrance')
door(20.2,6.0,0.8,'room')
door(22.55,6.0,0.7,'room')
door(24.3,6.0,0.8,'room')
door(20.3,7.2,0.8,'room')
door(23.7,7.2,0.8,'room')

# ---------- UNIT 2 (4.5) ----------
wall(S3,5.8,SB,5.8,0.10)
wall(S3,7.0,SB,7.0,0.10)
wall(32.0,Tmin,32.0,5.8,0.10)
wall(35.2,Tmin,35.2,5.8,0.0)    # living|kitchen open plan
wall(31.0,7.0,31.0,Tmax,0.10)
wall(33.5,7.0,33.5,Tmax,0.10)
wall(35.5,7.0,35.5,Tmax,0.10)
lab(30.3,3.8,'bedroom',2)
lab(33.6,3.8,'living',2)
lab(36.1,3.8,'kitchen',2)
lab(30.0,10.0,'bedroom',2)
lab(32.2,10.0,'bedroom',2)
lab(34.5,10.0,'bathroom',2)
lab(36.3,10.0,'storeroom',2)
lab(31.0,6.4,'corridor',2)
door(S3,6.3,0.95,'entrance')
door(30.3,5.8,0.8,'room')
door(33.6,5.8,0.8,'room')
door(30.0,7.0,0.8,'room')
door(32.2,7.0,0.8,'room')
door(34.5,7.0,0.7,'room')
door(36.3,7.0,0.7,'room')

lab(9.7,8.5,'corridor')
lab(27.0,10.0,'corridor')
door(9.7,5.364,0.95,'room')
door(27.3,6.852,0.95,'room')

def seg_poly(s0,t0,s1,t1,th):
    return LineString([xy(s0,t0),xy(s1,t1)]).buffer(th/2.0, cap_style=2, join_style=2)
wall_polys=[seg_poly(w[0],w[1],w[2],w[3],max(w[4],0.002)) for w in W]
for ring in (ring1,ring2):
    pts=[xy(s,t) for (s,t) in ring.exterior.coords]
    wall_polys.append(LineString(pts).buffer(0.1, cap_style=2, join_style=2))
walls_union=unary_union(wall_polys)
free_st = inner_st.difference(to_st(walls_union)).difference(unary_union(cores_st))
rooms=[g for g in (free_st.geoms if isinstance(free_st,MultiPolygon) else [free_st]) if g.area>=0.05]
def find_room(pt):
    p=Point(pt)
    for i,g in enumerate(rooms):
        if g.covers(p): return i
    return None
unit_area={}; assigned={}
for (s,t,ty,un) in LB:
    i=find_room((s,t))
    if i is None: print('LABEL NOT IN ROOM',round(s,2),round(t,2),ty,un); continue
    if i in assigned: print('DOUBLE LABEL room',i,assigned[i],(ty,un))
    assigned[i]=(ty,un)
    if un is not None: unit_area[un]=unit_area.get(un,0)+rooms[i].area
for i,g in enumerate(rooms):
    if i not in assigned:
        c=g.representative_point(); print('UNLABELED area',round(g.area,2),'st',round(c.x,2),round(c.y,2))
targets={0:86,1:74,2:87,3:73}
print('--- unit net ---')
for un in sorted(unit_area):
    print('unit',un,'net',round(unit_area[un],2),'target',targets[un],'diff',round(unit_area[un]-targets[un],2))
for i,g in enumerate(rooms):
    ty,un=assigned.get(i,('?','?')); c=g.representative_point()
    print(f'r{i}: {ty} u{un} {g.area:.2f} ({c.x:.2f},{c.y:.2f})')

# ---------- door / connectivity validation ----------
import itertools
def room_at(pt):
    p=Point(pt)
    for i,g in enumerate(rooms):
        if g.covers(p): return i
    return None
# match each door to a wall segment (st frame), get direction & thickness
def door_wall(s,t):
    best=None;bd=1e9
    for (s0,t0,s1,t1,th) in W+ring_edges:
        ln=LineString([(s0,t0),(s1,t1)])
        d=ln.distance(Point(s,t))
        if d<bd: bd=d;best=(s0,t0,s1,t1,th)
    return best,bd
adj={i:set() for i in range(len(rooms))}
# open-plan (zero thickness) adjacency: rooms touching across a zero wall
for (s0,t0,s1,t1,th) in W:
    if th==0:
        ln=LineString([(s0,t0),(s1,t1)])
        dxv,dyv=s1-s0,t1-t0; Ll=math.hypot(dxv,dyv); qx,qy=-dyv/Ll,dxv/Ll
        for k in range(1,20):
            tt=k/20.0; px=s0+dxv*tt; py=t0+dyv*tt
            a=room_at((px+qx*0.02,py+qy*0.02)); b=room_at((px-qx*0.02,py-qy*0.02))
            if a is not None and b is not None and a!=b:
                adj[a].add(b); adj[b].add(a)
door_info=[]
walls_st=unary_union([LineString([(w[0],w[1]),(w[2],w[3])]).buffer(max(w[4],0.002)/2,cap_style=2,join_style=2) for w in W]+[LineString([(e[0],e[1]),(e[2],e[3])]).buffer(0.1,cap_style=2,join_style=2) for e in ring_edges])
for (s,t,w,k) in DR:
    (s0,t0,s1,t1,th),bd=door_wall(s,t)
    dxv,dyv=s1-s0,t1-t0; Ll=math.hypot(dxv,dyv); qx,qy=-dyv/Ll,dxv/Ll
    off=max(th,0.002)/2+0.06
    a=room_at((s+qx*off,t+qy*off)); b=room_at((s-qx*off,t-qy*off))
    ex,ey=dxv/Ll*w/2,dyv/Ll*w/2
    opening=LineString([(s-ex,t-ey),(s+ex,t+ey)])
    own=LineString([(s0,t0),(s1,t1)]).buffer(max(th,0.002)/2,cap_style=2,join_style=2)
    cross=opening.intersection(walls_st.difference(own))
    fit = cross.length<0.03 and own.covers(Point(s-ex,t-ey)) and own.covers(Point(s+ex,t+ey))
    door_info.append((s,t,w,k,a,b,bd,fit))
    if a is not None and b is not None and a!=b:
        adj[a].add(b); adj[b].add(a)
    else:
        pass
print('--- doors ---')
for (s,t,w,k,a,b,bd,fit) in door_info:
    ta=assigned.get(a,('?','?')) if a is not None else ('CORE','')
    tb=assigned.get(b,('?','?')) if b is not None else ('CORE','')
    flag='' if bd<0.12 else '  <<OFF-WALL'
    if not fit: flag+='  <<DOOR-FIT'
    print(f'door ({s:.2f},{t:.2f}) {k} w{w} : {ta} <-> {tb} dist{bd:.3f}{flag}')
# connectivity per unit
def bfs(start):
    seen={start}; stack=[start]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); stack.append(y)
    return seen
print('--- connectivity ---')
for un in (0,1,2,3):
    rids=[i for i,(ty,u) in assigned.items() if u==un]
    # entrance room = unit corridor adjacent to entrance door
    ent=[i for i in rids if assigned[i][0]=='corridor']
    ok=True
    for i in rids:
        comp=bfs(i)
        if not (set(rids) <= comp):
            ok=False
    print('unit',un,'rooms',len(rids),'all-connected',ok)

# ---------- emit JSON + SVG ----------
def r2(p): return [round(p[0],2),round(p[1],2)]
walls_out=[]
for (s0,t0,s1,t1,th) in W:
    ln=LineString([xy(s0,t0),xy(s1,t1)])
    cl=ln.intersection(outline)
    parts=[]
    if cl.is_empty: continue
    if cl.geom_type=='LineString': parts=[cl]
    elif cl.geom_type=='MultiLineString': parts=list(cl.geoms)
    for p in parts:
        cs=list(p.coords)
        if len(cs)>=2:
            walls_out.append({"path":[r2(c) for c in cs],"thickness":round(th,2)})
for ring in (ring1,ring2):
    pts=[xy(s,t) for (s,t) in ring.exterior.coords]
    walls_out.append({"path":[r2(c) for c in pts],"thickness":0.2})
labels_out=[{"at":r2(xy(s,t)),"type":ty,**({"unit":un} if un is not None else {})} for (s,t,ty,un) in LB]
doors_out=[{"at":r2(xy(s,t)),"width":w,"kind":k} for (s,t,w,k) in DR]
out={"facade":FACADE,"walls":walls_out,"labels":labels_out,"doors":doors_out}
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
print('WROTE layout.json walls',len(walls_out),'labels',len(labels_out),'doors',len(doors_out))

# SVG
def sx(p): return p[0]
def sy(p): return 30.0-p[1]
cols={0:'#cfe3ff',1:'#d8f5d0',2:'#ffe6c7',3:'#f3d6f5',None:'#eeeeee'}
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="900" viewBox="-1 -2 39 33">']
svg.append(f'<polygon points="{" ".join(f"{sx(p)},{sy(p)}" for p in outline.exterior.coords)}" fill="#ffffff" stroke="#333" stroke-width="0.06"/>')
for i,g in enumerate(rooms):
    ty,un=assigned.get(i,(None,None))
    gg=to_xy(g)
    for poly in (gg.geoms if gg.geom_type=='MultiPolygon' else [gg]):
        pts=" ".join(f"{sx(p)},{sy(p)}" for p in poly.exterior.coords)
        svg.append(f'<polygon points="{pts}" fill="{cols.get(un,"#fff")}" stroke="none"/>')
for c in data['cores']:
    svg.append(f'<polygon points="{" ".join(f"{sx(p)},{sy(p)}" for p in c["polygon"])}" fill="#999" stroke="#333" stroke-width="0.05"/>')
for w in walls_out:
    pts=" ".join(f"{sx(p)},{sy(p)}" for p in w["path"])
    svg.append(f'<polyline points="{pts}" fill="none" stroke="#000" stroke-width="{max(w["thickness"],0.02)}" stroke-linecap="butt"/>')
for d in doors_out:
    x,y=d["at"]; svg.append(f'<circle cx="{sx((x,y))}" cy="{sy((x,y))}" r="0.18" fill="{"#c00" if d["kind"]=="entrance" else "#06c"}"/>')
for (s,t,ty,un) in LB:
    x,y=xy(s,t); svg.append(f'<text x="{sx((x,y))}" y="{sy((x,y))}" font-size="0.55" text-anchor="middle" fill="#222">{ty[:4]}{"" if un is None else un}</text>')
svg.append('</svg>')
open('/home/agent/work/layout.svg','w').write("\n".join(svg))
print('WROTE layout.svg')

# ---------- pure-python PNG render ----------
import zlib, struct
SC=22; PAD=12
Wpx=int(37.2*SC)+2*PAD; Hpx=int(30.2*SC)+2*PAD
buf=[[(255,255,255) for _ in range(Wpx)] for _ in range(Hpx)]
def px(x,y): return (int(PAD+x*SC), int(Hpx-PAD-y*SC))
def fill_poly(poly, color):
    pts=[px(x,y) for x,y in poly]
    ys=[p[1] for p in pts]; y0=max(0,min(ys)); y1=min(Hpx-1,max(ys))
    n=len(pts)
    for yy in range(y0,y1+1):
        xs=[]
        for i in range(n):
            x_a,y_a=pts[i]; x_b,y_b=pts[(i+1)%n]
            if (y_a<=yy<y_b) or (y_b<=yy<y_a):
                xs.append(x_a+(yy-y_a)*(x_b-x_a)/(y_b-y_a))
        xs.sort()
        for k in range(0,len(xs)-1,2):
            xa=int(math.ceil(xs[k])); xb=int(math.floor(xs[k+1]))
            for xx in range(max(0,xa),min(Wpx-1,xb)+1):
                buf[yy][xx]=color
def draw_line(a,b,color,th):
    ax,ay=px(*a); bx,by=px(*b); r=max(1,int(th*SC/2))
    steps=int(max(abs(bx-ax),abs(by-ay)))+1
    for i in range(steps+1):
        tt=i/steps; cx=int(ax+(bx-ax)*tt); cy=int(ay+(by-ay)*tt)
        for dy in range(-r,r+1):
            for dx in range(-r,r+1):
                if dx*dx+dy*dy<=r*r:
                    xx,yy=cx+dx,cy+dy
                    if 0<=xx<Wpx and 0<=yy<Hpx: buf[yy][xx]=color
unit_cols={0:(207,227,255),1:(216,245,208),2:(255,230,199),3:(243,214,245),None:(235,235,235)}
fill_poly(list(outline.exterior.coords),(255,255,255))
for i,g in enumerate(rooms):
    ty,un=assigned.get(i,(None,None)); gg=to_xy(g)
    for poly in (gg.geoms if gg.geom_type=='MultiPolygon' else [gg]):
        fill_poly(list(poly.exterior.coords),unit_cols.get(un,(255,255,255)))
for c in data['cores']:
    fill_poly(c['polygon'],(150,150,150))
for w in walls_out:
    pth=w["path"]
    for a,b in zip(pth[:-1],pth[1:]):
        draw_line(a,b,(0,0,0),max(w["thickness"],0.03))
for d in doors_out:
    x,y=d["at"]; cx,cy=px(x,y); col=(200,0,0) if d["kind"]=="entrance" else (0,90,200)
    for dy in range(-3,4):
        for dx in range(-3,4):
            if dx*dx+dy*dy<=9 and 0<=cx+dx<Wpx and 0<=cy+dy<Hpx: buf[cy+dy][cx+dx]=col
def chunk(typ,data):
    c=struct.pack(">I",len(data))+typ+data
    return c+struct.pack(">I",zlib.crc32(typ+data)&0xffffffff)
raw=b"".join(b"\x00"+b"".join(bytes(p) for p in row) for row in buf)
png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",Wpx,Hpx,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b"")
open('/home/agent/work/layout.png','wb').write(png)
print('WROTE layout.png',Wpx,Hpx)
