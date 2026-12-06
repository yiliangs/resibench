import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, box, Point, MultiPolygon
from shapely.ops import unary_union, polygonize

data = json.load(open('/home/agent/work/input.json'))
d = np.array([10.25-15.25, 6.88-0.42]); u = d/np.linalg.norm(d)
v = np.array([u[1], -u[0]])
def to_st(p):
    p = np.asarray(p, float); return np.stack([p@u, p@v], axis=-1)
def to_xy(p):
    p = np.asarray(p, float); return p[...,0:1]*u + p[...,1:2]*v
def R(x0,y0,x1,y1): return box(x0,y0,x1,y1)
def rr(x0,x1,y0,y1): return R(x0,y0,x1,y1)
FAC=0.35; DEM=0.25; INT=0.12; CW=0.2
plate_st = Polygon(to_st(np.array(data['outline'])))
inner = plate_st.buffer(-FAC, join_style=2)
cores_st = [Polygon(to_st(c['polygon'])) for c in data['cores']]
core_union = unary_union(cores_st)
core_wall = core_union.buffer(CW, join_style=2).difference(core_union)
Sleft=-10.5; Sright=17.0; Tbot=12.0; Ltop=33.5; Rtop=33.8
TS,LC,RC,A1,A2,U3L,U3R,CB = 23.2,-2.7,9.8,-1.8,7.8,-2.7,7.8,25.5
U3top=17.6; strip_top=19.15; U2top=33.5
targets=[72,72,55,50,72,72]

cells=[
 unary_union([R(Sleft,U3top,LC,TS), R(Sleft,Tbot,U3L,U3top)]).intersection(inner),
 unary_union([R(Sleft,TS,LC,CB), R(Sleft,CB,A1,Ltop)]).intersection(inner),
 R(A1,CB,A2,U2top).intersection(inner),
 unary_union([R(U3L,Tbot,U3R,U3top), R(3.05,U3top,7.6,strip_top)]).intersection(inner),
 unary_union([R(U3R,Tbot,Sright,U3top), R(RC,U3top,Sright,TS)]).intersection(inner),
 unary_union([R(RC,TS,Sright,CB), R(A2,CB,Sright,Rtop)]).intersection(inner),
]
corr=unary_union([R(LC,17.6,-1.1,CB),R(7.6,17.6,RC,CB),
                  R(-1.1,17.6,3.05,21.2),R(LC,23.76,RC,CB)]).difference(core_union).intersection(inner)

dem=[LineString([(LC,U3top),(LC,CB)]),LineString([(RC,U3top),(RC,CB)]),
     LineString([(Sleft,TS),(LC,TS)]),LineString([(RC,TS),(Sright,TS)]),
     LineString([(U3L,Tbot),(U3L,U3top)]),LineString([(U3R,Tbot),(U3R,U3top)]),
     LineString([(U3L,U3top),(3.05,U3top)]),LineString([(7.6,U3top),(U3R,U3top)]),
     LineString([(3.05,U3top),(3.05,strip_top)]),LineString([(7.6,U3top),(7.6,strip_top)]),
     LineString([(LC,CB),(RC,CB)]),
     LineString([(A1,CB),(A1,U2top)]),LineString([(A2,CB),(A2,U2top)]),
     LineString([(U3R,U3top),(RC,U3top)]),LineString([(U3L,U3top),(LC,U3top)]),
    ]
dem_band=unary_union([l.buffer(DEM/2,cap_style=2) for l in dem])

rooms={
0:[('bedroom',rr(-9.98,-6.4,16.8,23.2)),
   ('bedroom',rr(-9.98,-6.4,12.67,16.8)),
   ('living',rr(-6.4,-2.7,12.67,17.5)),
   ('kitchen',rr(-6.4,-4.2,17.5,20.0)),
   ('corridor',rr(-4.2,-2.7,17.5,21.0)),
   ('bathroom',rr(-6.4,-4.2,20.0,23.2)),
   ('storeroom',rr(-4.2,-2.7,21.0,23.2))],
1:[('corridor',unary_union([rr(-3.9,-2.7,23.2,25.5),rr(-3.9,-1.8,25.5,29.5)])),
   ('living',unary_union([rr(-10.03,-3.9,23.2,25.5),rr(-10.03,-5.9,25.5,29.5)])),
   ('kitchen',rr(-5.9,-3.9,25.5,27.5)),
   ('bathroom',rr(-5.9,-3.9,27.5,29.5)),
   ('bedroom',rr(-10.03,-5.9,29.5,32.84)),
   ('bedroom',rr(-5.9,-1.8,29.5,32.84))],
2:[('corridor',rr(-1.8,2.0,25.5,28.5)),
   ('bathroom',rr(2.0,4.0,25.5,28.5)),
   ('storeroom',rr(4.0,5.5,25.5,28.5)),
   ('kitchen',rr(5.5,7.8,25.5,28.5)),
   ('bedroom',rr(-1.8,2.0,28.5,33.5)),
   ('living',rr(2.0,7.8,28.5,33.5))],
3:[('corridor',rr(-2.7,0.3,16.0,17.6)),
   ('living',rr(-2.7,2.5,12.67,16.0)),
   ('kitchen',rr(2.5,4.6,12.67,16.0)),
   ('bedroom',rr(4.6,7.8,12.67,16.0)),
   ('bathroom',rr(0.3,3.0,16.0,17.6)),
   ('storeroom',unary_union([rr(3.0,5.0,16.0,17.6),rr(3.05,5.0,17.6,19.15)])),
   ('corridor',unary_union([rr(5.0,7.8,16.0,17.6),rr(5.0,7.6,17.6,19.15)]))],
4:[('bathroom',rr(7.8,9.8,12.69,15.0)),
   ('corridor',rr(7.8,9.8,15.0,17.6)),
   ('corridor',rr(9.8,10.9,12.69,23.2)),
   ('living',rr(10.9,14.0,12.69,17.6)),
   ('bedroom',rr(14.0,16.53,12.69,17.6)),
   ('kitchen',rr(10.9,14.0,17.6,20.0)),
   ('storeroom',rr(10.9,14.0,20.0,23.2)),
   ('bedroom',rr(14.0,16.53,17.6,23.2))],
5:[('corridor',rr(9.8,11.2,23.2,29.7)),
   ('living',unary_union([rr(11.2,16.44,23.2,25.5),rr(11.2,14.5,25.5,29.7)])),
   ('kitchen',rr(14.5,16.44,25.5,29.7)),
   ('bathroom',rr(7.8,9.8,25.5,28.0)),
   ('storeroom',rr(7.8,9.8,28.0,33.08)),
   ('bedroom',rr(9.8,13.1,29.7,33.08)),
   ('bedroom',rr(13.1,16.44,29.7,33.08))],
}
# open-plan (zero thickness) kitchen-living edges
open_edges=[LineString([(-6.4,17.5),(-4.2,17.5)]),
            LineString([(-5.9,25.5),(-5.9,27.5)]),
            LineString([(5.5,28.5),(7.8,28.5)]),
            LineString([(10.9,17.6),(14.0,17.6)])]
def is_open(e):
    return any(e.equals(o) for o in open_edges)

def rect_edges(poly):
    segs=[]
    polys=[poly] if poly.geom_type=='Polygon' else list(poly.geoms)
    for p in polys:
        c=list(p.exterior.coords)
        for a,b in zip(c,c[1:]):
            if Point(a).distance(Point(b))>1e-6: segs.append(LineString([a,b]))
    return segs
int_segs=[]
for ui,rl in rooms.items():
    cell=cells[ui]
    for typ,rp in rl:
        for e in rect_edges(rp):
            mid=e.interpolate(0.5,normalized=True)
            if cell.contains(mid) and cell.boundary.distance(mid)>0.05:
                int_segs.append(e)
uniq=[]
for e in int_segs:
    if not any(e.equals(f) for f in uniq): uniq.append(e)
int_band=unary_union([l.buffer(INT/2,cap_style=2) for l in uniq if not is_open(l)] or [Point(0,0).buffer(0)])
obs=unary_union([dem_band,core_union,core_wall,int_band])

print('=== unit net areas ===')
nets=[]
for ui,rl in rooms.items():
    tot=sum(rp.intersection(inner).difference(obs).area for _,rp in rl)
    nets.append(tot)
    print(f'U{ui} tgt {targets[ui]} net {tot:.2f} dev {100*(tot-targets[ui])/targets[ui]:+.1f}%')
for ui,rl in rooms.items():
    ru=unary_union([rp for _,rp in rl])
    print(f'U{ui} gap {cells[ui].difference(ru).area:.3f}')
print('corr net', corr.difference(obs).area)

# ---- doors (ST point on wall centerline, width, kind) ----
doors=[
 # U0
 (-2.7,19.0,0.95,'entrance'),(-3.3,17.5,0.9,'room'),(-4.2,18.5,0.8,'room'),
 (-4.2,20.5,0.7,'room'),(-3.3,21.0,0.7,'room'),(-8.0,16.8,0.8,'room'),
 (-6.4,15.0,0.8,'room'),(-6.4,18.5,0.8,'room'),
 # U1
 (-2.7,24.3,0.95,'entrance'),(-3.9,24.3,0.9,'room'),(-3.9,26.5,0.8,'room'),
 (-3.9,28.5,0.7,'room'),(-2.8,29.5,0.8,'room'),(-5.9,31.0,0.8,'room'),
 (-8.0,29.5,0.9,'room'),
 # U2
 (-0.9,25.5,0.95,'entrance'),(0.0,28.5,0.8,'room'),(2.0,26.5,0.7,'room'),
 (4.0,26.5,0.7,'room'),(5.5,26.5,0.8,'room'),(6.5,28.5,0.9,'room'),
 (2.0,30.0,0.9,'room'),
 # U3
 (-0.3,17.6,0.95,'entrance'),(-1.0,16.0,0.9,'room'),(0.3,16.8,0.7,'room'),
 (3.0,16.8,0.7,'room'),(5.0,16.8,0.7,'room'),(2.5,14.0,0.9,'room'),
 (4.6,14.0,0.8,'room'),(6.5,16.0,0.8,'room'),
 # U4
 (9.8,20.0,0.95,'entrance'),(10.9,16.0,0.9,'room'),(10.9,18.5,0.8,'room'),
 (10.9,21.5,0.7,'room'),(9.8,16.5,0.8,'room'),(8.9,15.0,0.7,'room'),
 (14.0,15.0,0.8,'room'),(14.0,18.5,0.8,'room'),(14.0,21.5,0.8,'room'),
 (15.0,17.6,0.8,'room'),
 # U5
 (9.8,24.3,0.95,'entrance'),(11.2,26.0,0.9,'room'),(9.8,26.5,0.7,'room'),
 (9.8,29.0,0.7,'room'),(10.5,29.7,0.8,'room'),(13.1,31.5,0.8,'room'),
 (14.5,27.0,0.9,'room'),
 # core doors (corridor <-> stair / lift)
 (2.95,20.2,1.0,'room'),(0.7,20.2,0.9,'room'),
]

# ---- free polygons per space ----
spaces=[]  # (name, unit_or_None, free_poly)
for ui,rl in rooms.items():
    for k,(typ,rp) in enumerate(rl):
        free=rp.intersection(inner).difference(obs)
        spaces.append((f'U{ui}_{typ}_{k}',ui,free))
corr_free=corr.difference(obs)
spaces.append(('corr',None,corr_free))

# door adjacency + connectivity
import collections
adj=collections.defaultdict(set)
door_report=[]
for (x,y,w,kind) in doors:
    p=Point(x,y)
    near=[name for name,ui,fp in spaces if fp.boundary.distance(p)<0.18 and fp.area>0.3]
    door_report.append((x,y,kind,near))
    for a in near:
        for b in near:
            if a!=b: adj[a].add(b)
print('=== door adjacency (should be 2 spaces) ===')
for x,y,kind,near in door_report:
    flag='' if len(near)==2 else '  <-- CHECK'
    print(f'({x},{y}) {kind}: {near}{flag}')
# connectivity: each unit room reachable from its entrance space; entrances link to corr
names=[n for n,_,_ in spaces]
comp={}
cid=0
for n in names:
    if n in comp: continue
    stack=[n]; comp[n]=cid
    while stack:
        cur=stack.pop()
        for nb in adj[cur]:
            if nb not in comp: comp[nb]=cid; stack.append(nb)
    cid+=1
print('=== components ===')
for ui in range(6):
    us=[n for n,uu,_ in spaces if uu==ui]
    cs=set(comp[n] for n in us)
    print(f'U{ui} components {cs} (1 means all connected)')
print('corr component', comp['corr'])

facade_band = plate_st.difference(inner)
print('=== room sizes / facade access ===')
for ui,rl in rooms.items():
    for k,(typ,rp) in enumerate(rl):
        free=rp.intersection(inner).difference(obs)
        fac = free.distance(facade_band)<0.02
        need = typ in ('living','bedroom')
        flag = '  <-- NO FACADE' if (need and not fac) else ''
        print(f'U{ui} {typ:9s} net {free.area:5.2f} facade={fac}{flag}')

# ================= OUTPUT =================
def clip_line_to_plate(ls):
    g=ls.intersection(plate_st)
    if g.is_empty: return []
    if g.geom_type=='LineString': return [g]
    if g.geom_type=='MultiLineString': return list(g.geoms)
    return []
def xy_path(coords):
    return [[round(float(x),2),round(float(y),2)] for x,y in to_xy(np.array(coords))]

walls=[]
for ls in dem:
    for seg in clip_line_to_plate(ls):
        walls.append({"path":xy_path(list(seg.coords)),"thickness":DEM})
for e in uniq:
    th=0.0 if is_open(e) else INT
    c=list(e.coords)
    if th>0 and len(c)==2:
        a=np.array(c[0]); b=np.array(c[1]); dirv=(b-a); dirv=dirv/np.linalg.norm(dirv)
        if inner.boundary.distance(Point(a))<0.08: a=a-dirv*0.25
        if inner.boundary.distance(Point(b))<0.08: b=b+dirv*0.25
        c=[tuple(a),tuple(b)]
    walls.append({"path":xy_path(c),"thickness":th})
for c in cores_st:
    ring=c.buffer(0.1,join_style=2).exterior.coords
    walls.append({"path":xy_path(list(ring)),"thickness":0.2})

labels=[]
for ui,rl in rooms.items():
    for typ,rp in rl:
        free=rp.intersection(inner).difference(obs)
        p=free.representative_point()
        X,Y=to_xy(np.array([p.x,p.y]))
        labels.append({"at":[round(float(X),2),round(float(Y),2)],"type":typ,"unit":ui})
cp=corr_free.representative_point()
X,Y=to_xy(np.array([cp.x,cp.y]))
labels.append({"at":[round(float(X),2),round(float(Y),2)],"type":"corridor"})

doors_out=[{"at":[round(float(x),2),round(float(y),2)],"width":w,"kind":k} for (x,y,w,k) in doors]
# transform door points to XY
doors_out=[]
for (x,y,w,k) in doors:
    X,Y=to_xy(np.array([x,y]))
    doors_out.append({"at":[round(float(X),2),round(float(Y),2)],"width":w,"kind":k})

out={"facade":FAC,"walls":walls,"labels":labels,"doors":doors_out}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('WROTE layout.json:',len(walls),'walls',len(labels),'labels',len(doors_out),'doors')


