import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = data['outline']
cores = data['cores']
theta = math.atan2(1.39, 11.92)
c, s = math.cos(theta), math.sin(theta)
def to_global(p):
    u, v = p
    return (round(u*c - v*s + 6.32, 2), round(u*s + v*c, 2))

FACADE = 0.30
# walls in local coords: (path, thickness)
W = []
def wall(pts, t):
    W.append((pts, t))

# ---- demising / core walls ----
# corridor A (public): u[0.03,2.98], v[10.64,13.15]
# stair walls: left u=2.98 (v10.64-13.15), bottom v=10.64 (u2.98-7.99),
#              right u=7.99 (v10.64-13.15), top v=13.15 (u2.98-7.99)
wall([(2.98,10.64),(2.98,13.15)], 0.20)   # stair left / corridor right
wall([(2.98,10.64),(7.99,10.64)], 0.20)   # stair bottom
wall([(7.99,10.64),(7.99,13.15)], 0.20)   # stair right
wall([(2.98,13.15),(7.99,13.15)], 0.20)   # stair top
# corridor A bottom = unit0 top demising (u0.03-2.98 at v10.64)
wall([(0.03,10.64),(2.98,10.64)], 0.20)
# corridor A left lower facade at u0.03 (v10.64-11.83) is facade; upper left demising to unit1 u0.03 (v11.83-13.15)
wall([(0.03,11.83),(0.03,13.15)], 0.20)
# corridor A top = unit1 entrance demising v13.15 (u0.03-2.98)
wall([(0.03,13.15),(2.98,13.15)], 0.20)
# unit0 | unit1 sliver right of stair
wall([(7.99,10.64),(8.35,10.64)], 0.20)
# enclose shaft2 (u6.24-6.34, v0.36-1.91) against spine wall u6
wall([(6.0,0.28),(6.45,0.28)], 0.10)
wall([(6.45,0.28),(6.45,2.0)], 0.10)
wall([(6.45,2.0),(6.0,2.0)], 0.10)
# enclose shaft1 (u1.95-2.14, v20.88-21.52) against wall u2.6
wall([(2.6,20.8),(1.9,20.8)], 0.10)
wall([(1.9,20.8),(1.9,21.6)], 0.10)
wall([(1.9,21.6),(2.6,21.6)], 0.10)
# unit0 top demising for u2.98-8.35 at v10.64? that's stair bottom (done) ; u8.35-12 facade.
# unit1 right boundary u8.35 facade; lower unit1 / connect band: wall v11.83 (u-3.6 to 0.03)? facade there.
# demising between unit0 and unit1 across connect band right of stair: none (stair separates)

# ---- UNIT 0 (lower block) ----
# hall: horizontal u[0,6] v[9.4,10.64]; vertical u[4.8,6.0] v[1.0,9.4]
wall([(-0.7,9.4),(5.0,9.4)], 0.12)         # hall horizontal bottom (stops at hall vertical)
wall([(5.0,0.0),(5.0,9.4)], 0.12)          # hall vertical left
wall([(6.0,0.0),(6.0,10.64)], 0.15)        # spine hall/right
# left bedrooms dividers
wall([(0.0,6.3),(5.0,6.3)], 0.12)
wall([(0.0,3.15),(5.0,3.15)], 0.12)
# Bath1 carve top-left of Bed1: u[-0.82,2.0] v[7.9,9.4]
wall([(-0.7,7.9),(2.0,7.9)], 0.10)
wall([(2.0,7.9),(2.0,9.4)], 0.10)
# right side
wall([(6.0,6.0),(12.0,6.0)], 0.12)         # living bottom
wall([(6.0,2.8),(8.6,2.8)], 0.12)          # kitchen bottom / bath2 top
wall([(8.6,2.8),(12.0,2.8)], 0.12)         # bed4 bottom / loggia top
wall([(8.6,0.0),(8.6,6.0)], 0.12)          # kitchen|bed4 , bath2|loggia
# ---- UNIT 1 (upper wing) ----
# hall vertical u[1.4,2.6] v[13.15,19.0]
wall([(1.4,13.15),(1.4,19.0)], 0.12)
wall([(2.6,13.15),(2.6,21.7)], 0.12)
wall([(1.4,19.0),(2.6,19.0)], 0.12)
# right side
wall([(2.6,16.4),(8.35,16.4)], 0.12)       # living bottom
wall([(5.4,13.15),(5.4,16.4)], 0.12)       # kitchen | bed3
# left side
wall([(-3.5,18.6),(1.4,18.6)], 0.12)       # bed1 bottom
wall([(-4.4,15.6),(1.4,15.6)], 0.12)       # bed2 bottom
wall([(-1.0,13.15),(1.4,13.15)], 0.12)     # bath1 bottom (pocket merges into storeroom)
wall([(-1.0,13.15),(-1.0,15.6)], 0.10)     # bath1 | storeroom
# loggia unit1 top-left carve from bed1: u[-3.6,-1.2] v[19.4,21.78]
wall([(-3.5,19.4),(-1.2,19.4)], 0.12)
wall([(-1.2,19.4),(-1.2,21.7)], 0.12)

# labels local: (u,v,type,unit)
L = [
 (3.0,9.95,'corridor',0),       # hall0 (L-shaped)
 (1.0,8.6,'bathroom',0),        # bath1
 (2.4,7.8,'bedroom',0),         # bed1 (L)
 (2.4,4.7,'bedroom',0),         # bed2
 (2.4,1.5,'bedroom',0),         # bed3
 (9.0,8.3,'living',0),
 (7.3,4.4,'kitchen',0),
 (10.3,4.4,'bedroom',0),        # bed4
 (7.3,1.4,'bathroom',0),        # bath2
 (10.3,1.4,'balcony',0),        # loggia0
 (2.0,14.5,'corridor',1),       # hall1
 (5.5,19.0,'living',1),
 (4.0,14.8,'kitchen',1),
 (6.9,14.8,'bedroom',1),        # bed3
 (-1.0,20.0,'bedroom',1),       # bed1 (L)
 (-1.0,17.0,'bedroom',1),       # bed2
 (0.2,14.4,'bathroom',1),       # bath1
 (-2.3,14.4,'storeroom',1),
 (-2.4,20.5,'balcony',1),       # loggia1
 (1.5,11.9,'corridor',None),    # public corridor A
]

# doors local: (u,v,width,kind, orientation) orientation 'h' wall horizontal (door along x), 'v' vertical
D = [
 (1.5,10.64,1.0,'entrance'),   # unit0 entrance from corridorA
 (1.5,13.15,1.0,'entrance'),   # unit1 entrance from corridorA
 (2.98,11.9,0.9,'room'),       # stair door to corridorA
 # unit0 room doors
 (5.0,7.0,0.8,'room'),         # bed1 from hall vertical
 (5.0,4.7,0.8,'room'),         # bed2
 (5.0,1.6,0.8,'room'),         # bed3
 (1.0,9.4,0.7,'room'),         # bath1 from hall horizontal
 (6.0,7.5,0.9,'room'),         # living from hall
 (6.0,4.5,0.8,'room'),         # kitchen from hall
 (10.5,6.0,0.8,'room'),        # bed4 from living
 (6.0,2.3,0.7,'room'),         # bath2 from hall (clear of shaft)
 (10.5,2.8,0.8,'room'),        # loggia0 from bed4
 # unit1 room doors
 (1.4,18.8,0.8,'room'),        # bed1 from hall
 (1.4,17.0,0.8,'room'),        # bed2
 (1.4,14.4,0.7,'room'),        # bath1
 (-2.3,15.6,0.7,'room'),       # storeroom from bed2
 (2.6,17.5,0.9,'room'),        # living from hall
 (2.6,14.8,0.8,'room'),        # kitchen from hall
 (6.5,16.4,0.8,'room'),        # bed3 from living
 (-2.4,19.4,0.8,'room'),       # loggia1 from bed1
]

# ---- build global output ----
walls_out = [{"path":[list(to_global(p)) for p in pts], "thickness":t} for pts,t in W]
labels_out = []
for u,v,typ,unit in L:
    g = to_global((u,v))
    d = {"at":list(g),"type":typ}
    if unit is not None: d["unit"]=unit
    labels_out.append(d)
doors_out = [{"at":list(to_global((u,v))),"width":w,"kind":k} for u,v,w,k in D]
out = {"facade":FACADE,"walls":walls_out,"labels":labels_out,"doors":doors_out}

# ---- area check in LOCAL coords (use local outline) ----
def to_local(p):
    x,y=p[0]-6.32,p[1]
    return (x*c+y*s,-x*s+y*c)
loc_outline = Polygon([to_local(p) for p in outline])
loc_cores = [Polygon([to_local(p) for p in co['polygon']]) for co in cores]
interior = loc_outline.buffer(-FACADE)
wall_union = unary_union([LineString(pts).buffer(t/2.0, cap_style=2, join_style=2) if t>0 else LineString(pts) for pts,t in W])
core_union = unary_union(loc_cores)
free = interior.difference(wall_union).difference(core_union)
polys = list(free.geoms) if isinstance(free,(MultiPolygon,)) else [free]
# match labels
from shapely.geometry import MultiPoint
results=[]
used=set()
for u,v,typ,unit in L:
    pt=Point(u,v)
    best=None
    for i,p in enumerate(polys):
        if p.contains(pt):
            best=i;break
    if best is None:
        results.append((typ,unit,None,'NO LABEL MATCH'))
    else:
        results.append((typ,unit,round(polys[best].area,2),f'poly{best}'))
        used.add(best)
print("ROOM AREAS:")
tot={0:0.0,1:0.0}
for typ,unit,a,info in results:
    print(f"  unit{unit} {typ:10s} {a} {info}")
    if unit in tot and a and typ!='balcony': tot[unit]+=a
print("net unit0",round(tot[0],2),"target 103")
print("net unit1",round(tot[1],2),"target 92")
unlab=[round(p.area,2) for i,p in enumerate(polys) if i not in used and p.area>0.05]
print("unlabelled polys:",unlab)
facade_band = loc_outline.difference(interior)
covered = unary_union(polys+[wall_union,core_union,facade_band]).intersection(loc_outline).area
print("coverage frac (incl facade)", round(covered/loc_outline.area,4))
json.dump(out, open('/home/agent/work/layout.json','w'))
print("wrote layout.json")
