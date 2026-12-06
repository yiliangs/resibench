import json, math
from shapely.geometry import Polygon, LineString, box, Point, MultiPoint
from shapely.ops import unary_union, polygonize, snap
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

FAC = 0.40
Tbot, Ttop = -2.64, 13.37
CB, CT = 4.09, 6.73
EBTtop, EBTbot = 16.51, -5.71

# usable floor = outline minus facade band minus cores
inner = ost.buffer(-FAC, join_style=2)
usable = inner.difference(core_union)

# ---- room definitions: (unit, type, polygon) tiling usable floor ----
R = []
def rm(u,t,p): R.append((u,t,p))
def bx(s0,t0,s1,t1): return box(s0,t0,s1,t1)

# boundaries
U0E=12.56; B2=21.0; SB=24.0; EBs=41.5
# PUBLIC circulation
rm(None,'corridor', bx(12.56,1.87,14.61,6.06))          # lobby by lift
rm(None,'corridor', bx(17.25,CB,33.57,CT))              # main corridor
rm(None,'corridor', bx(17.25,Tbot,SB,CB))               # SW entrance hall
# UNIT 0 SW full width
rm(0,'living',  bx(6.17,Tbot,9.4,5.0))
rm(0,'kitchen', bx(6.17,5.0,9.4,9.2))
rm(0,'bedroom', bx(6.17,9.2,9.4,Ttop))
rm(0,'bedroom', bx(9.4,Tbot,12.56,6.2))
rm(0,'bathroom',bx(9.4,6.2,12.56,9.6))
rm(0,'corridor',bx(9.4,9.6,12.56,Ttop))
# UNIT 2 (2.5) pocket + small strip
rm(2,'living',  bx(12.56,6.06,17.25,10.2))
rm(2,'kitchen', bx(12.56,10.2,17.25,Ttop))
rm(2,'bedroom', bx(17.25,CT,19.4,Ttop))
rm(2,'bathroom',bx(19.4,CT,B2,9.6))
rm(2,'corridor',bx(19.4,9.6,B2,Ttop))
# UNIT 4 (3.5) north strip B2-41.5
rm(4,'living',  bx(B2,9.9,27.5,Ttop))
rm(4,'bedroom', bx(27.5,9.9,32.0,Ttop))
rm(4,'bedroom', bx(32.0,9.9,36.5,Ttop))
rm(4,'kitchen', bx(36.5,9.9,41.5,Ttop))
rm(4,'corridor',bx(B2,CT,29.0,9.9))
rm(4,'bathroom',bx(29.0,CT,33.5,9.9))
rm(4,'storeroom',bx(33.5,CT,41.5,9.9))
# UNIT 3 (3.5) south strip SB-41.5
rm(3,'living',  bx(SB,Tbot,29.0,0.9))
rm(3,'bedroom', bx(29.0,Tbot,33.5,0.9))
rm(3,'bedroom', bx(33.5,Tbot,37.5,0.9))
rm(3,'kitchen', bx(37.5,Tbot,41.5,0.9))
rm(3,'corridor',bx(SB,0.9,31.0,CB))
rm(3,'bathroom',bx(31.0,0.9,35.0,CB))
rm(3,'storeroom',bx(35.0,0.9,41.5,CB))
# UNIT 1 (4.5) end block
rm(1,'corridor',bx(45.31,4.09,47.88,6.73))
rm(1,'living',  bx(41.5,11.6,48.42,EBTtop))
rm(1,'bedroom', bx(41.5,6.73,45.0,11.6))
rm(1,'kitchen', bx(45.0,6.73,48.42,11.6))
rm(1,'bedroom', bx(41.5,EBTbot,45.0,-0.9))
rm(1,'bedroom', bx(45.0,EBTbot,48.42,-0.9))
rm(1,'bathroom',bx(41.5,-0.9,44.0,4.09))
rm(1,'dining',  bx(44.0,-0.9,48.42,4.09))

# clip rooms to usable, report
rooms=[]
for u,t,p in R:
    pc = p.intersection(usable)
    if pc.area < 0.5:
        print('WARN tiny', u,t, pc.area); continue
    rooms.append((u,t,pc))

# ---- derive walls from adjacency ----
# For each pair of rooms sharing an edge, create wall segment.
# Also walls between rooms and cores, and along facade are handled by facade band.
def edges(poly):
    out=[]
    def ring(coords):
        for a,b in zip(coords[:-1],coords[1:]):
            out.append((a,b))
    if poly.geom_type=='Polygon':
        ring(list(poly.exterior.coords))
    else:
        for g in poly.geoms: ring(list(g.exterior.coords))
    return out

# collect all room edges with owner
allrooms = rooms  # includes public corridors
# build wall segments: shared boundaries between distinct spaces
segs=defaultdict(list)
def key(a,b):
    a=(round(a[0],3),round(a[1],3)); b=(round(b[0],3),round(b[1],3))
    return (a,b) if a<b else (b,a)
edge_owner={}
for i,(u,t,p) in enumerate(allrooms):
    for a,b in edges(p):
        k=key(a,b)
        edge_owner.setdefault(k,[]).append(i)

DEM=0.20; PART=0.12
walls=[]
for k,owners in edge_owner.items():
    a,b=k
    if len(owners)==1:
        # boundary to outside/core/facade -> need wall if adjacent to core or another unit gap
        continue
    # two owners
    u1=allrooms[owners[0]][0]; u2=allrooms[owners[1]][0]
    if u1==u2:
        thk=PART
    else:
        thk=DEM
    walls.append(([a,b],thk))

# walls between rooms and cores: room edges that lie on core boundary
core_b = core_union.boundary
for i,(u,t,p) in enumerate(allrooms):
    for a,b in edges(p):
        ls=LineString([a,b])
        if ls.length>0.05 and core_b.distance(ls)<0.02 and ls.within(core_b.buffer(0.03)):
            walls.append(([a,b],DEM))

# merge collinear wall segments
print('raw wall segs', len(walls))
# coverage check via reconstruction
lines=[LineString([a,b]) for (a,b),t in walls if t>0]
lines.append(inner.boundary)
for c in cores_st: lines.append(c.boundary)
mls=unary_union(lines)
polys=[p for p in polygonize(mls) if ost.contains(p.representative_point())]
ua=defaultdict(float); unl=0
for p in polys:
    hit=None
    for u,t,rp in rooms:
        if rp.contains(p.representative_point()) or p.contains(Point(*rp.representative_point().coords[0])):
            hit=(u,t);break
    if hit is None: unl+=p.area
    elif hit[0] is not None: ua[hit[0]]+=p.area
print('cells',len(polys),'coverage %.1f%%'%(100*sum(p.area for p in polys)/ost.area),'unlabeled %.1f'%unl)
for u in sorted(ua): print('unit',u,'%.1f'%ua[u],'target',data['programme'][u]['net_area'])
