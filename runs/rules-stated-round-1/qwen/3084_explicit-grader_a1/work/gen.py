import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
TH = math.radians(22.56951721065301)
C, S = math.cos(TH), math.sin(TH)
def world(u, v):
    return (round(u*C - v*S, 2), round(u*S + v*C, 2))
def uv(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

outline = Polygon(inp['outline'])
cores = [Polygon(c['polygon']) for c in inp['cores']]
FAC = 0.3
outline_uv = Polygon([uv(p) for p in inp['outline']])
cores_uv = [Polygon([uv(p) for p in c['polygon']]) for c in inp['cores']]

walls_uv = []
def W(pts, t):
    walls_uv.append((pts, t))

# party walls
W([(8.35,-1.8),(8.35,9.05)], 0.15)
W([(12.05,-1.8),(12.05,9.05)], 0.15)
W([(15.9,-1.8),(15.9,9.05)], 0.15)
W([(19.72,-1.8),(19.72,9.05)], 0.10)
W([(23.58,-1.8),(23.58,10.5)], 0.15)
# unit north wall (to corridor)
W([(4.5,9.05),(23.58,9.05)], 0.15)
# hall strip walls
for u in (7.125, 9.45, 14.675, 17.125, 22.395):
    W([(u,4.4),(u,9.05)], 0.1)
# living / middle band wall
W([(4.5,4.4),(23.58,4.4)], 0.1)
# bath / kitchen walls
W([(4.5,6.0),(7.125,6.0)], 0.1)
W([(9.45,6.0),(12.05,6.0)], 0.1)
W([(12.05,6.0),(14.675,6.0)], 0.1)
W([(17.125,6.0),(19.72,6.0)], 0.1)
W([(19.72,6.0),(22.395,6.0)], 0.1)
# shaft rings (closed)
def ring(u0,u1,v0,v1,t=0.1):
    W([(u0,v0),(u1,v0),(u1,v1),(u0,v1),(u0,v0)], t)
ring(4.43,6.67,7.66,7.98)    # S3
ring(9.76,12.01,7.66,7.98)   # S4
ring(12.09,14.33,7.66,7.98)  # S6
ring(17.43,19.68,7.66,7.98)  # S1
ring(19.76,21.98,7.66,7.98)  # S5
ring(8.38,8.76,5.90,6.28)    # S2
# unit 5
# finger south edge of staircase core, offset south so wall north face meets the core
fe = [uv(p) for p in [[19.9,13.59],[22.08,14.51]]]
fs_wall = [(23.58, fe[0][1]-0.075), (26.05, fe[1][1]-0.075)]
W(fs_wall, 0.15)                        # finger south edge (hall/staircase)
W([(23.58,2.915),(26.05,2.915)], 0.30)  # S7 wall hall/kitchen (thick to clear shaft)
W([(23.58,0.85),(26.05,0.85)], 0.12)    # bath/kitchen
W([(26.05,-2.0),(26.05,6.28)], 0.30)    # strip/wing
W([(26.05,-2.6),(30.6,-2.6)], 0.35)     # living/bedroom

labels_uv = [
    (6.3,1.4,'living',0), (5.6,8.6,'kitchen',0), (5.6,5.2,'bathroom',0), (7.7,8.2,'corridor',0),
    (10.2,1.4,'living',1), (10.7,8.6,'kitchen',1), (10.7,5.2,'bathroom',1), (9.1,8.2,'corridor',1),
    (14.0,1.4,'living',2), (13.3,8.6,'kitchen',2), (13.3,5.2,'bathroom',2), (15.3,8.2,'corridor',2),
    (17.8,1.4,'living',3), (18.5,8.6,'kitchen',3), (18.5,5.2,'bathroom',3), (16.5,8.2,'corridor',3),
    (21.6,1.4,'living',4), (21.0,8.6,'kitchen',4), (21.0,5.2,'bathroom',4), (23.0,8.2,'corridor',4),
    (28.3,2.0,'living',5), (28.3,-4.8,'bedroom',5), (24.8,1.9,'kitchen',5), (24.8,-0.4,'bathroom',5), (24.8,3.9,'corridor',5),
    (14.0,9.8,'corridor',None),
]
doors_uv = [
    (7.7,9.05,0.95,'entrance','h'), (8.92,9.05,0.95,'entrance','h'), (15.3,9.05,0.95,'entrance','h'),
    (16.5,9.05,0.95,'entrance','h'), (23.0,9.05,0.95,'entrance','h'), (24.8,4.843,0.95,'entrance','h'),
    (7.7,4.4,0.9,'room','h'), (8.9,4.4,0.9,'room','h'), (15.3,4.4,0.9,'room','h'), (16.5,4.4,0.9,'room','h'), (23.0,4.4,0.9,'room','h'),
    (7.125,5.2,0.8,'room','v'), (9.45,5.2,0.8,'room','v'), (14.675,5.2,0.8,'room','v'), (17.125,5.2,0.8,'room','v'), (22.395,5.2,0.8,'room','v'),
    (7.125,7.0,0.8,'room','v'), (9.45,7.0,0.8,'room','v'), (14.675,7.0,0.8,'room','v'), (17.125,7.0,0.8,'room','v'), (22.395,7.0,0.8,'room','v'),
    (26.05,3.9,0.9,'room','v'), (26.05,1.9,0.8,'room','v'), (26.05,-0.4,0.8,'room','v'), (27.2,-2.6,0.9,'room','h'),
]

out = {"facade": FAC,
       "walls": [{"path":[world(u,v) for u,v in pts], "thickness":t} for pts,t in walls_uv],
       "labels": [{"at":world(u,v), "type":ty, **({"unit":un} if un is not None else {})} for u,v,ty,un in labels_uv],
       "doors": [{"at":world(u,v), "width":w, "kind":k} for u,v,w,k,_ in doors_uv]}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)

# ---------- self check ----------
def band_uv(pts, t):
    ls = LineString(pts)
    return ls.buffer(t/2, cap_style=2, join_style=2)
wall_bands = [band_uv(p,t) for p,t in walls_uv if t>0]
# door openings
openings = []
for u,v,w,k,d in doors_uv:
    if d=='h': openings.append(box(u-w/2, v-0.2, u+w/2, v+0.2))
    else: openings.append(box(u-0.2, v-w/2, u+0.2, v+w/2))
walls_u = unary_union(wall_bands)
walls_open = walls_u.difference(unary_union(openings))
core_u = unary_union(cores_uv)
inner = outline_uv.buffer(-FAC)
free = inner.difference(core_u).difference(walls_u)
lines = unary_union([inner.boundary, core_u.boundary, walls_u.boundary])
cells = [c for c in polygonize(lines) if c.area > 1e-6 and c.intersection(free).area > 0.99*c.area]
print('cells:', len(cells))
lab_cells = {}
for u,v,ty,un in labels_uv:
    p = Point(u,v)
    found = [c for c in cells if c.contains(p)]
    if not found:
        print('LABEL NOT IN CELL', u,v,ty,un)
        continue
    lab_cells[(ty,un,u,v)] = found[0]
# merge cells per label key (unit,type) - check multiple cells per space
from collections import defaultdict
space_cells = defaultdict(list)
for (ty,un,u,v),c in lab_cells.items():
    space_cells[(ty,un)].append(c)
net = defaultdict(float)
for (ty,un),cs in space_cells.items():
    a = sum(c.area for c in cs)
    if un is not None and ty!='balcony': net[un]+=a
    print('space', ty, un, 'cells', len(cs), 'area %.2f'%a)
print('net per unit:', {k:round(v,2) for k,v in sorted(net.items())})
targets={0:37,1:37,2:37,3:37,4:37,5:63}
for k,t in targets.items():
    ok = abs(net[k]-t)<=0.1*t
    print('unit',k,'net %.2f target %d %s'%(net[k],t,'OK' if ok else 'FAIL'))
# coverage
rooms = unary_union([c for cs in space_cells.values() for c in cs])
covered = unary_union([rooms, core_u, walls_u, outline_uv.difference(inner)])
print('coverage %.3f'%(covered.intersection(outline_uv).area/outline_uv.area))
# overlaps
print('room-core overlap %.4f'%rooms.intersection(core_u).area)
# unclaimed free cells
claimed = unary_union([c for cs in space_cells.values() for c in cs])
left = free.difference(claimed)
print('unclaimed free area %.2f'%left.area)
if left.area>0.05:
    for g in (left.geoms if hasattr(left,'geoms') else [left]):
        if g.area>0.02:
            print('  unclaimed piece area %.3f at'%g.area, [round(x,2) for x in g.centroid.coords[0]])
# min angle check for living/bedroom/kitchen
def min_angle(poly):
    m=180
    for g in (poly.geoms if hasattr(poly,'geoms') else [poly]):
        r=list(g.exterior.coords)
        for i in range(len(r)-1):
            a,b,c=r[i-1],r[i],r[i+1]
            v1=(a[0]-b[0],a[1]-b[1]); v2=(c[0]-b[0],c[1]-b[1])
            d=(v1[0]*v2[0]+v1[1]*v2[1])/(math.hypot(*v1)*math.hypot(*v2)+1e-12)
            ang=math.degrees(math.acos(max(-1,min(1,d))))
            m=min(m,ang)
    return m
for (ty,un),cs in space_cells.items():
    if ty in ('living','bedroom','kitchen'):
        print('min angle', ty, un, '%.1f'%min_angle(unary_union(cs)))
