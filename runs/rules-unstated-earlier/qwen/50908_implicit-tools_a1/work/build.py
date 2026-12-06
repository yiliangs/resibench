import math, json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geom import OUTLINE, STAIR, LIFT, rot, inv

FAC = 0.3
outline = Polygon(OUTLINE)
stair = Polygon(STAIR); lift = Polygon(LIFT)
def L(poly): return Polygon([rot(p) for p in poly.exterior.coords])
outline_l=L(outline); stair_l=L(stair); lift_l=L(lift)

walls=[]; labels=[]; doors=[]
def W(p,t): walls.append((p,t))
def Lab(p,ty,u=None): labels.append((p,ty,u))
def D(p,w,k): doors.append((p,w,k))

su0,su1,sv0,sv1=12.06,16.27,9.47,12.15
o=0.1
# core walls
W([(su0-o,8.0),(su0-o,sv1+o)],0.2)            # stair west / pc east
W([(su0-o,sv0-o),(su1+o,sv0-o)],0.2)          # stair south
W([(su0-o,sv1+o),(19.29,sv1+o)],0.2)          # stair+lift north (to facade)
W([(16.42,10.5),(16.42,sv1+o)],0.3)           # stair-east/lift-west seal
# public corridor vertical u[10.0,11.96] v[8.0,13.6]
W([(10.0,8.0),(10.0,13.6)],0.15)              # pc west
W([(10.0,8.0),(11.96,8.0)],0.2)               # pc south
W([(2.95,8.0),(10.0,8.0)],0.2)                # demising west
W([(10.0,13.6),(11.96,13.6)],0.2)             # pc north (unit0 entrance)
# public landing north of stair+lift u[11.96,17.98] v[12.25,13.6]
W([(11.96,13.6),(17.98,13.6)],0.2)            # landing north
W([(17.98,12.25),(17.98,13.6)],0.2)           # landing east
Lab((11.1,11.0),"corridor")
D((su0-o,10.8),1.0,"room")                    # stair west access
D((14.0,sv1+o),1.0,"room")                    # stair north access
D((17.2,sv1+o),0.9,"room")                    # lift access
D((11.1,8.0),1.0,"entrance")                  # unit1
D((11.1,13.6),1.0,"entrance")                 # unit0

# ================= UNIT 1 (south) =================
# west bedrooms to facade; east wall u=8.0
W([(8.0,-0.9),(8.0,8.0)],0.15)
W([(2.9,5.5),(8.0,5.5)],0.15)
W([(2.9,2.9),(8.0,2.9)],0.15)                 # bed2/bed3 near facade jog
# corridor vertical u[8.0,9.3]
W([(9.4,-0.9),(9.4,7.0)],0.15)
W([(9.4,5.0),(16.57,5.0)],0.15)               # living north
W([(12.0,5.0),(12.0,9.37)],0.15)              # kitchen west
W([(9.4,7.0),(12.0,7.0)],0.15)                # bath north / corridor-top south
Lab((5.6,7.0),"bedroom",1)
Lab((5.6,4.4),"bedroom",1)
Lab((5.9,1.2),"bedroom",1)
Lab((8.65,3.0),"corridor",1)
Lab((12.8,2.2),"living",1)
Lab((14.1,7.2),"kitchen",1)
Lab((10.6,6.0),"bathroom",1)
D((8.0,7.0),0.8,"room"); D((8.0,4.4),0.8,"room"); D((8.0,1.6),0.8,"room")
D((9.4,2.5),0.9,"room"); D((12.0,7.5),0.8,"room"); D((10.6,7.0),0.8,"room")

# ================= UNIT 0 =================
# main band v[16.8,18.2] u[6.0,14.6]; south wall leaves branch+pc open
W([(7.2,16.8),(10.0,16.8)],0.2)
W([(11.96,16.8),(14.6,16.8)],0.2)
W([(5.7,18.2),(19.29,18.2)],0.2)              # band north / bedrooms south
# north bedrooms v[18.2,22.07]
W([(10.3,18.2),(10.3,22.37)],0.2)
W([(14.6,18.2),(14.6,22.37)],0.2)
# entrance stub u[10.0,11.96] v[13.6,16.8]
W([(10.0,13.6),(10.0,16.8)],0.2)              # stub west (bath/WC east)
W([(11.96,13.6),(11.96,16.8)],0.2)            # stub east / kitchen west
# kitchen u[11.96,14.6] v[13.6,16.8]; living u[14.6,18.99] v[13.6,18.2] open
W([(14.6,13.6),(14.6,16.8)],0.0)
W([(14.6,16.8),(14.6,18.2)],0.2)              # living west / band east
# west branch u[6.0,7.2] v[8.0,16.8]
W([(7.2,8.0),(7.2,16.8)],0.2)                 # branch east
W([(6.0,8.0),(6.0,12.48)],0.2)                # branch west (bed4 east)
# bath u[7.2,10.3] v[14.8,16.8]; WC u[7.2,10.3] v[12.48,14.8]
W([(7.2,14.8),(10.0,14.8)],0.2)
# west-middle bed4 u[3.25,6.0]; store u[7.2,10.3] v[10.2,12.48]
W([(2.9,12.48),(6.0,12.48)],0.2)              # bed4 north
W([(7.2,12.48),(10.0,12.48)],0.2)             # store north / WC south
W([(7.2,10.2),(10.0,10.2)],0.2)               # store south
Lab((8.1,20.0),"bedroom",0); Lab((12.4,20.0),"bedroom",0); Lab((16.8,20.0),"bedroom",0)
Lab((4.6,10.5),"bedroom",0)
Lab((16.7,15.5),"living",0); Lab((13.2,15.0),"kitchen",0)
Lab((8.7,15.9),"bathroom",0); Lab((8.7,13.6),"bathroom",0)
Lab((8.7,11.3),"storeroom",0)
Lab((10.0,17.6),"corridor",0)
D((8.1,18.2),0.8,"room"); D((12.4,18.2),0.8,"room"); D((16.8,18.2),0.8,"room")
D((6.0,10.5),0.8,"room"); D((7.2,11.3),0.8,"room")
D((8.7,16.8),0.8,"room"); D((7.2,13.6),0.8,"room")
D((13.0,16.8),0.9,"room")

# ---------------- verify ----------------
def band(path,t):
    return LineString(path).buffer(t/2,cap_style=2,join_style=2) if t>0 else LineString(path).buffer(0.001)
facade_band=outline_l.difference(outline_l.buffer(-FAC))
solid=unary_union([facade_band]+[band(p,t) for p,t in walls]+[stair_l,lift_l])
free=outline_l.difference(solid)
rooms=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
def find(pt):
    p=Point(pt)
    for r in rooms:
        if r.contains(p): return r
    return None
ua={0:0.,1:0.}; seen={}
for pt,ty,u in labels:
    r=find(pt)
    if r is None: print("NO ROOM",pt,ty,u); continue
    key=id(r)
    print(f"{ty:10s} u={u} area={r.area:6.2f} at {pt}")
    if u is not None: ua[u]+=r.area
print("unit areas",{k:round(v,1) for k,v in ua.items()},"targets 0:126 1:106")
print("total labeled",round(sum(ua.values()),1))

# ---- connectivity via doors + open plan ----
import itertools
room_of={}
for i,(pt,ty,u) in enumerate(labels):
    room_of[i]=find(pt)
def room_at(p):
    q=Point(p)
    for r in rooms:
        if r.contains(q): return r
    return None
edges=set()
def link(a,b):
    if a is not None and b is not None and a is not b:
        edges.add((min(id(a),id(b)),max(id(a),id(b))))
# doors: sample perpendicular to nearest wall
for (p,w,k) in doors:
    best=None;bd=1e9
    for path,t in walls:
        ls=LineString(path); d=ls.distance(Point(p))
        if d<bd: bd=d;best=(path,t)
    path,t=best
    # find segment containing projection
    pr=LineString(path).interpolate(LineString(path).project(Point(p)))
    # tangent
    coords=list(path); seg=None
    for a,b in zip(coords[:-1],coords[1:]):
        if LineString([a,b]).distance(pr)<0.05: seg=(a,b);break
    if seg is None: seg=(coords[0],coords[1])
    (ax,ay),(bx,by)=seg
    tx,ty2=bx-ax,by-ay; ln=math.hypot(tx,ty2); tx,ty2=tx/ln,ty2/ln
    nx,ny=-ty2,tx
    off=(t/2+0.15) if t>0 else 0.15
    ra=room_at((p[0]+nx*off,p[1]+ny*off)); rb=room_at((p[0]-nx*off,p[1]-ny*off))
    link(ra,rb)
# open plan zero-thickness walls connect sides
for path,t in walls:
    if t==0:
        coords=list(path)
        for a,b in zip(coords[:-1],coords[1:]):
            mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
            tx,ty2=b[0]-a[0],b[1]-a[1]; ln=math.hypot(tx,ty2); nx,ny=-ty2/ln,tx/ln
            link(room_at((mx+nx*0.1,my+ny*0.1)),room_at((mx-nx*0.1,my-ny*0.1)))
# build graph over label indices
id2idx={id(r):i for i,r in room_of.items() if r is not None}
adj={i:set() for i in room_of}
for a,b in edges:
    if a in id2idx and b in id2idx:
        adj[id2idx[a]].add(id2idx[b]); adj[id2idx[b]].add(id2idx[a])
def comp(start):
    seen={start};st=[start]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y);st.append(y)
    return seen
print("--- connectivity per unit ---")
for u in (0,1):
    idxs=[i for i,(pt,ty,uu) in enumerate(labels) if uu==u]
    comps=[]
    rem=set(idxs)
    while rem:
        c=comp(next(iter(rem)))&rem
        comps.append(c); rem-=c
    print("unit",u,"components:",[[labels[i][1] for i in c] for c in comps])
# public corridor connects to stair? check stair door links pc to a core-adjacent space
pc_idx=[i for i,(pt,ty,uu) in enumerate(labels) if ty=="corridor" and uu is None][0]
print("public corridor neighbors:",[labels[j][1: ] for j in adj[pc_idx]])

# ---- export JSON (world coords) ----
def r2(p): return [round(p[0],2),round(p[1],2)]
out={"facade":FAC,
 "walls":[{"path":[r2(inv(p)) for p in path],"thickness":t} for path,t in walls],
 "labels":[{"at":r2(inv(pt)),"type":ty,**({"unit":u} if u is not None else {})} for pt,ty,u in labels],
 "doors":[{"at":r2(inv(p)),"width":w,"kind":k} for p,w,k in doors]}
with open("layout.json","w") as f: json.dump(out,f)
print("wrote layout.json")

# ---- SVG plot (local frame, y flipped) ----
def polys(g): return list(g.geoms) if hasattr(g,'geoms') else [g]
S=28; H=24*S
def svgpoly(g,fill,stroke='none',op=1.0):
    pts=' '.join(f'{x*S:.1f},{H-y*S:.1f}' for x,y in g.exterior.coords)
    return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" opacity="{op}"/>'
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{20*S}" height="{H}">']
svg.append(svgpoly(outline_l,'#ffffff','k'))
for gg in polys(facade_band): svg.append(svgpoly(gg,'#cccccc'))
cols={0:'#cfe8ff',1:'#ffe8cf'}
for pt,ty,u in labels:
    r=find(pt)
    if r is not None: svg.append(svgpoly(r,cols.get(u,'#eeeeee'),'none',0.7))
for path,t in walls:
    if t>0:
        for gg in polys(LineString(path).buffer(t/2,cap_style=2,join_style=2)):
            svg.append(svgpoly(gg,'k'))
    else:
        pts=' '.join(f'{x*S:.1f},{H-y*S:.1f}' for x,y in path)
        svg.append(f'<polyline points="{pts}" fill="none" stroke="k" stroke-dasharray="3,3"/>')
for cp in [stair_l,lift_l]: svg.append(svgpoly(cp,'#888888','k'))
for pt,ty,u in labels:
    svg.append(f'<text x="{pt[0]*S:.1f}" y="{H-pt[1]*S:.1f}" font-size="9" text-anchor="middle">{ty[:4]}{u if u is not None else ""}</text>')
for p,w,k in doors:
    svg.append(f'<circle cx="{p[0]*S:.1f}" cy="{H-p[1]*S:.1f}" r="3" fill="red"/>')
svg.append('</svg>')
open("plan.svg","w").write('\n'.join(svg))
print("wrote plan.svg")
