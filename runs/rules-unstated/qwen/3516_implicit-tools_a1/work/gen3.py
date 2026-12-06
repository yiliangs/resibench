import json, math
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union, polygonize
from collections import defaultdict

data = json.load(open('/home/agent/work/input.json'))
th = math.atan2(21.67-20.89, 15.28-13.57)
C, S = math.cos(th), math.sin(th)
def st(x,y): return (x*C+y*S, -x*S+y*C)
def xy(a,b): return (round(a*C-b*S,2), round(a*S+b*C,2))
outline = Polygon(data['outline'])
ost = Polygon([st(*p) for p in data['outline']])
cores_st = [Polygon([st(*p) for p in c['polygon']]) for c in data['cores']]
core_union = unary_union(cores_st)
FAC=0.40
facband = ost.difference(ost.buffer(-FAC, join_style=2))

Tbot,Ttop=-2.80,13.55   # extend slightly past nominal to reach facade
CB,CT=4.09,6.73
EBTtop,EBTbot=16.70,-5.90
U0E=12.56; B2=24.0; EBs=41.5; SB=24.0

R=[]
def rm(u,t,s0,t0,s1,t1): R.append((u,t,box(s0,t0,s1,t1)))
# public
rm(None,'corridor',12.56,-0.19,14.61,6.06)   # lobby fills notch around lift
rm(None,'corridor',17.25,CB,33.57,CT)
rm(None,'corridor',17.25,Tbot,24.0,CB)       # SW entrance hall
# unit0 SW
rm(0,'living',6.0,Tbot,9.4,5.0)
rm(0,'kitchen',6.0,5.0,9.4,9.2)
rm(0,'bedroom',6.0,9.2,9.4,Ttop)
rm(0,'corridor',9.4,0.0,12.56,6.06)
rm(0,'bedroom',9.4,6.06,12.56,Ttop)
rm(0,'bathroom',9.4,Tbot,12.56,0.0)
rm(0,'storeroom',12.56,Tbot,17.25,-1.53)     # sliver south of stair B
# unit2 (2.5)
rm(2,'kitchen',12.56,6.06,17.25,10.2)
rm(2,'bedroom',12.56,10.2,17.25,Ttop)
rm(2,'living',17.25,9.13,B2,Ttop)
rm(2,'corridor',17.25,CT,20.5,9.13)
rm(2,'bathroom',20.5,CT,22.5,9.13)
rm(2,'storeroom',22.5,CT,B2,9.13)
# unit4 (3.5) north
rm(4,'living',B2,9.13,29.5,Ttop)
rm(4,'bedroom',29.5,9.13,33.5,Ttop)
rm(4,'bathroom',33.5,9.13,35.5,Ttop)
rm(4,'bedroom',35.5,9.13,39.0,Ttop)
rm(4,'kitchen',39.0,9.13,41.5,Ttop)
rm(4,'corridor',B2,CT,33.5,9.13)
rm(4,'storeroom',33.5,CT,41.5,9.13)
# unit3 (3.5) south strip
rm(3,'living',24.0,Tbot,29.5,1.5)
rm(3,'bedroom',29.5,Tbot,33.5,1.5)
rm(3,'bathroom',33.5,Tbot,35.5,1.5)
rm(3,'bedroom',35.5,Tbot,39.0,1.5)
rm(3,'kitchen',39.0,Tbot,41.5,1.5)
rm(3,'corridor',24.0,1.5,33.5,CB)
rm(3,'storeroom',33.5,1.5,41.5,CB)
# unit1 (4.5) end block
rm(1,'corridor',45.31,4.09,48.60,6.73)     # entrance hall east of stair A
rm(1,'living',41.5,6.73,45.31,EBTtop)      # north wing west, north facade
rm(1,'dining',45.31,6.73,48.60,11.6)       # east facade
rm(1,'kitchen',45.31,11.6,48.60,EBTtop)    # NE corner
rm(1,'corridor',44.0,EBTbot,45.5,4.09)     # south hall
rm(1,'bathroom',41.5,-0.9,44.0,4.09)
rm(1,'bedroom',41.5,EBTbot,44.0,-0.9)      # south facade
rm(1,'bedroom',45.5,EBTbot,48.60,-0.9)     # south+east facade
rm(1,'bedroom',45.5,-0.9,48.60,4.09)       # east facade

def edges(poly):
    out=[]
    cs=list(poly.exterior.coords)
    for a,b in zip(cs[:-1],cs[1:]): out.append((a,b))
    return out
def key(a,b):
    a=(round(a[0],4),round(a[1],4)); b=(round(b[0],4),round(b[1],4))
    return (a,b) if a<b else (b,a)
DEM=0.20; PART=0.12
# node all room boundaries together
allb=unary_union([p.boundary for u,t,p in R])
segs=[]
def collect(g):
    if g.geom_type=='LineString': segs.append(list(g.coords))
    else:
        for gg in g.geoms: collect(gg)
collect(allb)
def side_owner(pt):
    for u,t,p in R:
        if p.contains(Point(pt)): return u
    if core_union.contains(Point(pt)): return 'CORE'
    if not ost.contains(Point(pt)): return 'OUT'
    return 'GAP'
walls=[]
for cs in segs:
    for a,b in zip(cs[:-1],cs[1:]):
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
        if L<0.02: continue
        nx,ny=-dy/L*0.02,dx/L*0.02
        o1=side_owner((mx+nx,my+ny)); o2=side_owner((mx-nx,my-ny))
        if o1=='OUT' or o2=='OUT': continue
        if o1=='GAP' or o2=='GAP': continue
        if o1=='CORE' or o2=='CORE':
            walls.append(([list(a),list(b)],DEM))
        elif o1==o2:
            walls.append(([list(a),list(b)],PART))
        else:
            walls.append(([list(a),list(b)],DEM))
# also explicit core-facing walls for stair A in bar (rooms end at 41.5 / corridor 33.57)
# stair A bar enclosure
for a,b in [((33.57,4.09),(41.5,4.09)),((33.57,6.73),(41.5,6.73)),((33.57,4.70),(33.57,6.09)),
            ((41.5,4.09),(45.31,4.09)),((41.5,6.73),(45.31,6.73)),((45.31,4.09),(45.31,6.73))]:
    walls.append(([list(a),list(b)],DEM))
# stair B enclosure faces not covered by room edges
for a,b in [((12.56,-1.53),(17.25,-1.53)),((17.25,-1.53),(17.25,6.06)),((14.61,-0.19),(14.61,6.06)),
            ((12.56,6.06),(17.25,6.06)),((12.66,0.07),(12.66,1.87)),((12.66,1.87),(14.36,1.87)),((14.36,0.07),(14.36,1.87))]:
    walls.append(([list(a),list(b)],DEM))
# shafts
for a,b in [((47.88,2.38),(47.88,4.58)),((47.88,4.58),(48.07,4.58)),((47.88,2.38),(48.07,2.38)),
            ((47.89,6.25),(47.89,8.44)),((47.89,8.44),(48.07,8.44)),((47.89,6.25),(48.07,6.25))]:
    walls.append(([list(a),list(b)],DEM))

# dedup walls
seen=set(); uw=[]
for pts,t in walls:
    k=key(pts[0],pts[1])
    if k in seen: continue
    seen.add(k); uw.append((pts,t))
walls=uw

# ---- coverage union ----
room_union=unary_union([p for u,t,p in R])
wall_band=unary_union([LineString(pts).buffer(t/2,cap_style=2) for pts,t in walls if t>0])
cov=unary_union([room_union,core_union,facband,wall_band]).intersection(ost)
print('coverage %.2f%%'%(100*cov.area/ost.area))

# ---- net area estimate via reconstruction (inner facade face) ----
inner=ost.buffer(-FAC, join_style=2)
lines=[LineString(pts) for pts,t in walls if t>0]
lines.append(inner.boundary)
for c in cores_st: lines.append(c.boundary)
polys=[p for p in polygonize(unary_union(lines)) if inner.contains(p.representative_point())]
wb=wall_band
ua=defaultdict(float); unl=0; pub=0; unlcells=[]
for p in polys:
    hit=None
    for u,t,rp in R:
        if rp.contains(p.representative_point()): hit=(u,t);break
    net=p.area - p.intersection(wb).area
    if hit is None:
        unl+=p.area; unlcells.append((round(p.area,2), tuple(round(v,2) for v in p.representative_point().coords[0])))
    elif hit[0] is None: pub+=net
    else: ua[hit[0]]+=net
print('cells',len(polys),'unlabeled %.1f'%unl,'public %.1f'%pub)
print('unlabeled cells (area, centroid):', sorted(unlcells, reverse=True)[:20])
for u in sorted(ua): print('unit',u,'net~%.1f'%ua[u],'target',data['programme'][u]['net_area'])

# ---- doors (st coords) ----
D=[]  # (s,t,kind,width)
def door(s,t,kind,w=0.9): D.append((s,t,kind,w))
# entrances
door(12.56,3.0,'entrance',1.0)
door(18.5,6.73,'entrance',1.0)
door(26.0,6.73,'entrance',1.0)
door(26.0,4.09,'entrance',1.0)
door(45.31,5.4,'entrance',1.0)
# public <-> stairs
door(14.61,3.0,'room',1.2)
door(17.25,5.4,'room',1.2)
door(17.25,1.0,'room',1.2)
door(33.57,5.4,'room',1.2)
door(20.0,4.09,'room',1.5)
# unit0
door(9.4,2.5,'room'); door(9.4,5.5,'room'); door(7.7,9.2,'room')
door(11.0,6.06,'room'); door(11.0,0.0,'room'); door(12.56,-2.2,'room')
# unit2
door(18.5,9.13,'room'); door(20.5,8.0,'room'); door(22.5,8.0,'room')
door(17.25,11.5,'room'); door(14.9,10.2,'room'); door(17.25,8.0,'room'); door(23.0,9.13,'room')
# unit4
door(26.0,9.13,'room'); door(33.5,8.0,'room'); door(40.0,9.13,'room')
door(37.0,9.13,'room'); door(34.5,9.13,'room'); door(29.5,11.0,'room')
# unit3
door(26.0,1.5,'room'); door(33.5,2.8,'room'); door(40.0,1.5,'room')
door(37.0,1.5,'room'); door(34.5,1.5,'room'); door(29.5,-0.5,'room')
# unit1
door(46.5,6.73,'room'); door(46.5,11.6,'room'); door(45.31,9.0,'room')
door(45.4,4.09,'room'); door(44.0,1.5,'room'); door(44.0,-3.0,'room')
door(45.5,-3.0,'room'); door(45.5,1.5,'room'); door(45.31,13.5,'room')

# ---- connectivity check ----
def owner_at(pt):
    for i,(u,t,p) in enumerate(R):
        if p.contains(Point(pt)): return ('R',i)
    for ci,c in enumerate(cores_st):
        if c.contains(Point(pt)): return ('C',ci)
    return None
parent={}
def find(x):
    parent.setdefault(x,x)
    while parent[x]!=x:
        parent[x]=parent[parent[x]]; x=parent[x]
    return x
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: parent[ra]=rb
for i in range(len(R)): find(('R',i))
for ci in range(len(cores_st)): find(('C',ci))
bad=[]
for s,t,kind,w in D:
    found=None
    for nx_,ny_ in [(0.03,0),(0,0.03),(0.03,0.03)]:
        a=owner_at((s+nx_,t+ny_)); b=owner_at((s-nx_,t-ny_))
        if a and b and a!=b:
            found=(a,b); break
    if not found:
        bad.append((s,t,kind)); continue
    union(found[0],found[1])
print('doors not spanning two spaces:', bad)
for u in range(5):
    nodes=[('R',i) for i,(uu,t,p) in enumerate(R) if uu==u]
    roots=set(find(n) for n in nodes)
    print('unit',u,'room-components',len(roots))
pub=[('R',i) for i,(uu,t,p) in enumerate(R) if uu is None]
roots=set(find(n) for n in pub+[('C',i) for i in range(len(cores_st))])
print('public+core components:',len(roots))
# entrance check: each unit entrance door connects unit to public/core
for s,t,kind,w in D:
    if kind=='entrance':
        a=owner_at((s+0.03,t)); b=owner_at((s-0.03,t))
        if not(a and b): a=owner_at((s,t+0.03)); b=owner_at((s,t-0.03))
        print('entrance at',(s,t),'connects',a,b)

doors=[{'at':xy(s,t),'width':w,'kind':k} for s,t,k,w in D]
json.dump({'facade':FAC,
           'walls':[{'path':[xy(*p) for p in pts],'thickness':t} for pts,t in walls],
           'labels':[{'at':xy(*p.representative_point().coords[0]),'type':t,**({'unit':u} if u is not None else {})} for u,t,p in R],
           'doors':doors}, open('/home/agent/work/layout_test.json','w'))
print('walls',len(walls),'labels',len(R),'doors',len(doors))
