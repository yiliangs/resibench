import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

C, S = 2/math.sqrt(5), 1/math.sqrt(5)
def unrot(p):
    u, v = p
    return (round(C*u - S*v, 2), round(S*u + C*v, 2))
def rot(p):
    x, y = p
    return (C*x + S*y, -S*x + C*y)

outline = [[7.73,16.61],[7.7,16.67],[6.43,19.15],[7.44,19.82],[6.74,21.19],[3.86,26.84],[2.77,26.41],[1.37,29.13],[1.34,29.19],[0.0,31.78],[1.0,32.45],[0.75,32.95],[0.76,32.95],[0.69,33.09],[9.56,37.59],[9.78,37.71],[10.17,37.9],[10.25,37.75],[10.34,37.58],[13.68,30.97],[13.78,30.78],[13.23,30.5],[14.15,28.71],[14.33,28.8],[14.72,29.0],[18.23,22.07],[18.22,22.06],[18.29,21.92],[18.27,21.91],[21.72,15.35],[21.34,15.15],[21.16,15.05],[22.08,13.27],[22.59,13.54],[22.74,13.24],[26.45,6.06],[26.57,5.84],[26.75,5.48],[26.47,5.34],[22.76,3.43],[22.77,3.42],[23.14,2.35],[20.4,0.93],[19.79,1.89],[16.46,0.17],[16.46,0.16],[16.14,0.0],[14.11,3.94],[14.19,3.98],[13.74,4.85],[12.66,6.94],[13.7,7.64],[11.66,11.61],[10.32,14.23],[9.2,13.78],[7.82,16.45]]
cores = [[[12.85,30.5],[13.91,28.45],[9.76,26.31],[8.71,28.36]],
         [[21.85,12.98],[17.66,10.82],[16.6,12.87],[20.79,15.04]],
         [[18.33,9.82],[18.53,9.43],[18.35,9.33],[18.14,9.73]]]
OP = Polygon(outline)
CP = [Polygon(c) for c in cores]

FAC = 0.3
T = 0.15
t = 0.12
walls, labels, doors = [], [], []
def W(path, th=T): walls.append((path, th))
def L(u, v, ty, un=None): labels.append((u, v, ty, un))
def D(u, v, w, kind): doors.append((u, v, w, kind))

# ================= spine corridor =================
# left wall u=19.0, v 1.78..21.47
W([(19.0,1.78),(19.0,21.47)])
# right wall: stair2 left face -> bulge(u20.5..22.5, v4.16..8.7) -> u20.5 -> stair1 left face
W([(20.634,1.780),(20.603,4.088),(22.3,4.16),(22.3,8.7),(20.5,8.7),(20.5,19.10),(20.496,19.168),(20.473,21.471)])
W([(19.0,1.78),(20.634,1.78)])          # bottom end
W([(19.0,21.471),(20.473,21.471)])     # top end
D(20.57,2.9,1.0,'room')               # corridor->stair2
D(20.485,20.3,1.0,'room')              # corridor->stair1
L(19.75,12.0,'corridor')

# ================= unit 3 (mid-right, 3.5rm, 64) =================
# bottom boundary along stair2 top edge
W([(20.603,4.088),(25.321,4.155),(25.99,4.16)])
# top boundary along stair1 bottom edge
W([(20.496,19.168),(25.165,19.226),(25.99,19.23)])
# hall left column u20.5..21.95 v8.7..16.5 ; bath below hall
W([(21.95,8.7),(21.95,19.17)], t)
W([(20.5,16.5),(21.95,16.5)], t)       # hall | bath
# living v8.7..12.0 right ; kitchen v12.0..14.3 ; bed1 v14.3..19.17
W([(21.95,12.0),(25.99,12.0)], t)      # living | kitchen
W([(21.95,14.3),(25.99,14.3)], t)      # kitchen | bed1
# bed2 = right of bulge v4.16..8.7 ; door to living at v8.7
W([(22.3,8.7),(25.99,8.7)], t)
L(24.2,6.4,'bedroom',3)                # bed2
L(24.0,10.3,'living',3)
L(21.2,12.5,'corridor',3)              # hall
L(24.0,13.1,'kitchen',3)
L(24.0,16.7,'bedroom',3)               # bed1
L(21.2,17.8,'bathroom',3)
D(21.2,8.7,1.0,'entrance')             # on bulge top wall -> hall
D(21.95,10.3,0.9,'room')               # hall->living
D(21.95,13.1,0.8,'room')               # hall->kitchen
D(21.95,15.5,0.8,'room')               # hall->bed1
D(21.2,16.5,0.8,'room')                # hall->bath
D(24.0,8.7,0.9,'room')                 # living->bed2 (open wall, door)

# ================= unit 1 (mid-left, 2.5rm, 50) =================
W([(15.6,4.8),(19.0,4.8)])            # bottom
W([(15.6,8.15),(19.0,8.15)], t)        # bath/kitchen/store | living
W([(17.39,4.8),(17.39,8.15)], t)      # bath | kitchen/store
W([(17.39,5.3),(19.0,5.3)], t)         # store | kitchen
W([(14.3,12.8),(19.0,12.8)], t)        # living | bedroom
W([(15.4,19.17),(19.0,19.17)])         # top (unit1 | unit2 strip)
L(16.6,6.0,'bathroom',1)
L(18.2,5.05,'storeroom',1)
L(18.2,6.7,'kitchen',1)
L(16.8,10.5,'living',1)
L(16.8,16.0,'bedroom',1)
D(19.0,10.5,1.0,'entrance')
D(16.6,8.15,0.8,'room')
D(18.2,8.15,0.8,'room')
D(18.2,5.3,0.8,'room')
D(17.0,12.8,0.8,'room')

# ================= unit 0 (bottom-left, 3.5rm, 60) =================
# living = strip(v1.78..4.16) + right column(u18.6..20.5, v-0.6..1.78), one open L
W([(16.5,1.78),(18.6,1.78)], 0)        # kitchen | living (open)
W([(14.4,1.78),(16.5,1.78)])           # bath | living strip (door)
W([(18.6,-3.9),(18.6,1.78)], t)        # left rooms | hall/living-right
W([(16.5,-0.5),(16.5,1.78)], t)         # bath | kitchen
W([(14.4,-0.5),(18.6,-0.5)], t)          # bed1 | bath/kitchen
W([(18.6,-0.6),(20.5,-0.6)], 0)        # hall | living-right (open)
W([(14.4,-3.9),(20.5,-3.9)], t)        # bed1/hall | bed2
W([(20.5,-8.3),(20.5,1.78)])           # unit0 | unit4 (through bay)
# shaft ring (unit4 side)
W([(20.576,0.139),(20.791,0.148),(20.786,0.586),(20.585,0.590),(20.576,0.139)])
L(19.4,0.6,'living',0)
L(17.5,0.9,'kitchen',0)
L(15.6,0.3,'bathroom',0)
L(16.5,-2.0,'bedroom',0)
L(17.5,-5.5,'bedroom',0)
L(19.5,-2.2,'corridor',0)
D(19.0,2.9,1.0,'entrance')
D(16.0,1.78,0.8,'room')                # living->bath
D(18.6,-2.0,0.8,'room')                # hall->bed1
D(19.5,-3.9,0.8,'room')                # hall->bed2

# ================= unit 4 (bottom-right, 2.5rm, 42) =================
W([(20.634,1.780),(25.348,1.838),(26.26,1.84)])  # top along stair2 bottom
W([(22.95,-4.3),(22.95,1.78)], t)      # kitchen/bath | living
W([(20.5,-1.5),(22.95,-1.5)], t)       # kitchen | bath
W([(20.5,-4.3),(26.26,-4.3)], t)       # bath/living | bedroom
L(21.7,0.2,'kitchen',4)
L(21.7,-2.9,'bathroom',4)
L(24.5,-1.0,'living',4)
L(23.5,-5.7,'bedroom',4)
D(24.0,1.81,1.0,'entrance')
D(22.95,0.2,0.8,'room')
D(22.95,-2.9,0.8,'room')
D(24.5,-4.3,0.8,'room')

# ================= unit 2 (top-left, 2.5rm, 51) =================
# corridor = strip(v19.17..21.47) + hall(u18.05..19.5, v21.47..26), one open L
W([(15.4,21.471),(18.05,21.471)])      # bedroom top | strip
W([(18.925,21.471),(21.5,21.471)])     # bath/hall top | spine end / stair
W([(18.05,21.471),(18.05,26.0)], t)    # bedroom | hall
W([(19.5,21.471),(19.5,26.0)], t)      # bath/kitchen | hall
W([(19.5,23.5),(21.5,23.5)], t)        # bath | kitchen
W([(14.4,26.0),(18.05,26.0)], t)       # bedroom | living
W([(18.05,26.0),(19.5,26.0)], 0)       # hall | living (open)
W([(19.5,26.0),(21.5,26.0)], t)        # kitchen | living
W([(21.5,21.471),(21.5,29.35)])        # unit2 | unit5
W([(20.473,21.471),(21.5,21.485)])     # stair1 top edge (unit2 part)
L(18.7,23.0,'corridor',2)
L(16.2,23.7,'bedroom',2)
L(20.5,22.5,'bathroom',2)
L(20.5,24.7,'kitchen',2)
L(18.0,27.5,'living',2)
D(19.0,20.3,1.0,'entrance')
D(18.05,23.5,0.8,'room')               # hall->bedroom
D(19.5,22.5,0.8,'room')                # hall->bath
D(19.5,24.7,0.8,'room')                # hall->kitchen
D(16.5,26.0,0.8,'room')                # living->bedroom
D(20.5,26.0,0.8,'room')                # living->kitchen

# ================= unit 5 (top-right, 1.5rm, 32) =================
W([(21.5,21.485),(25.133,21.533),(26.05,21.54)])  # bottom along stair1 top
W([(21.5,25.5),(26.05,25.5)], t)       # living | kitchen/bath
W([(23.65,25.5),(23.65,29.05)], t)     # kitchen | bath
L(23.7,23.5,'living',5)
L(22.6,27.3,'kitchen',5)
L(24.7,27.3,'bathroom',5)
D(23.5,21.56,1.0,'entrance')
D(22.6,25.5,0.8,'room')
D(24.7,25.5,0.8,'room')

# ================= emit =================
out = {"facade": FAC,
       "walls": [{"path":[unrot(p) for p in path], "thickness": th} for path,th in walls],
       "labels": [{"at": unrot((u,v)), "type": ty, **({"unit":un} if un is not None else {})} for u,v,ty,un in labels],
       "doors": [{"at": unrot((u,v)), "width": w, "kind": k} for u,v,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'))

# ================= simulate =================
facade_band = OP.difference(OP.buffer(-FAC))
wallpolys = [LineString([unrot(p) for p in path]).buffer(th/2, cap_style=2, join_style=2)
             for path,th in walls if th>0]
WP = unary_union(wallpolys)
free = OP.difference(facade_band).difference(WP)
for c in CP: free = free.difference(c)
for path,th in walls:
    if th==0:
        free = free.difference(LineString([unrot(p) for p in path]).buffer(0.002, cap_style=2))
spaces = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
print('n spaces', len(spaces))
assigned = {}
for u,v,ty,un in labels:
    p = Point(unrot((u,v)))
    hit = [i for i,s in enumerate(spaces) if s.contains(p)]
    if not hit:
        print('LABEL MISS', ty, un, unrot((u,v))); continue
    assigned.setdefault(hit[0], []).append((ty,un))
unit_area = {}
for i,s in enumerate(spaces):
    lab = assigned.get(i)
    if not lab:
        print('UNLABELED %.2f at %s' % (s.area, tuple(round(c,1) for c in s.representative_point().coords[0]))); continue
    if len(lab)>1: print('MULTI LABEL', lab)
    ty,un = lab[0]
    print('%-10s u=%s %6.2f' % (ty, un, s.area))
    if un is not None and ty!='balcony': unit_area[un]=unit_area.get(un,0)+s.area
targets={0:60,1:50,2:51,3:64,4:42,5:32}
for k,tg in targets.items():
    a=unit_area.get(k,0)
    print('unit %d target %d got %.1f %s' % (k,tg,a,'OK' if abs(a-tg)<=0.1*tg else 'FAIL'))
cov = unary_union([facade_band,WP]+CP+spaces).area
print('coverage %.2f%%' % (100*cov/OP.area))
corr = sum(s.area for i,s in enumerate(spaces) if assigned.get(i) and assigned[i][0]==('corridor',None))
print('corridor %.1f (%.2f%%)' % (corr,100*corr/OP.area))
