import json
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union, polygonize
from collections import defaultdict

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
cores = []
for c in data['cores']:
    p = c['polygon']
    cores.append(Polygon(p) if not isinstance(p, dict) else Polygon(p['exterior'], p['holes']))

FACADE = 0.4
walls, labels, doors = [], [], []
def W(path, t): walls.append((path, t))
def L(x, y, typ, unit=None): labels.append((x, y, typ, unit))
def D(x, y, w, kind): doors.append((x, y, w, kind))

# ---- global / core walls ----
W([[3.0,7.41],[15.3,7.41]], 0.2)
W([[10.66,7.41],[10.66,10.13]], 0.2)
W([[10.66,10.13],[15.3,10.13]], 0.2)
W([[3.0,10.13],[6.2,10.13]], 0.2)
W([[14.98,7.41],[14.98,10.13]], 0.2)
W([[6.2,7.41],[6.2,10.13]], 0.2)
W([[2.0,17.2],[15.0,17.2]], 0.25)          # unit1/2 boundary
W([[0.5,27.36],[14.3,27.36]], 0.2)         # unit2 north / stair B south
W([[8.2,27.36],[8.2,30.27]], 0.2)          # stair B west
W([[3.5,27.36],[3.5,30.27]], 0.2)          # unit2 storage appendix | unit3 west strip
W([[0.5,30.27],[3.5,30.27]], 0.2)          # appendix north
W([[3.5,30.27],[8.2,30.27]], 0.0)          # unit3 west strip open to main
W([[8.2,30.27],[12.575,30.27]], 0.2)       # stair B north
W([[12.575,27.36],[12.575,30.27]], 0.35)   # stair B / elevator gap
W([[12.575,28.96],[14.3,28.96]], 0.2)      # elevator north
W([[0.3,37.44],[12.8,37.44]], 0.25)        # unit3/4 boundary
W([[7.38,44.49],[11.68,44.49]], 0.2)       # stair A south
W([[7.38,44.49],[7.38,47.5]], 0.2)         # stair A west
W([[7.38,47.2],[11.68,47.2]], 0.2)         # stair A north
W([[11.68,44.49],[11.68,47.2]], 0.2)       # stair A east
W([[0.0,47.5],[7.38,47.5]], 0.25)          # unit4 west strip | unit5

# ---- UNIT 0 ----
W([[6.6,0.0],[6.6,7.41]], 0.2)
W([[9.6,0.0],[9.6,3.0]], 0.2)
W([[9.6,4.6],[9.6,7.41]], 0.2)             # gap y3.0-4.6 open hall->living
W([[6.6,3.0],[9.6,3.0]], 0.2)
W([[6.6,5.2],[9.6,5.2]], 0.2)
W([[9.6,3.0],[15.3,3.0]], 0.2)
D(5.0,7.41,0.8,'room')
L(4.0,8.8,'storeroom',0)
L(4.8,3.5,'bedroom',0)
L(8.1,1.5,'kitchen',0)
L(8.1,6.3,'bathroom',0)
L(12.3,5.2,'living',0)
L(12.3,1.5,'bedroom',0)
D(11.5,7.41,0.95,'entrance')
D(12.3,3.0,0.8,'room')
D(6.6,4.1,0.8,'room')
D(8.1,3.0,0.8,'room')
D(8.1,5.2,0.8,'room')

# ---- UNIT 1 ----
W([[6.2,10.13],[6.2,17.2]], 0.3)
W([[9.0,12.2],[9.0,17.2]], 0.3)
W([[6.2,12.2],[9.0,12.2]], 0.3)
W([[6.2,15.0],[9.0,15.0]], 0.3)
W([[9.0,14.4],[15.0,14.4]], 0.3)
W([[6.2,10.13],[10.66,10.13]], 0.0)        # kitchen open to living
L(8.0,8.8,'kitchen',1)
L(12.0,11.2,'living',1)
L(12.0,16.0,'bedroom',1)
L(4.5,14.8,'bedroom',1)
L(7.6,13.5,'corridor',1)
L(7.6,16.2,'bathroom',1)
D(12.5,10.13,0.95,'entrance')
D(12.0,14.4,0.8,'room')
D(6.2,13.5,0.8,'room')
D(7.6,15.0,0.8,'room')
D(9.0,13.5,0.8,'room')

# ---- UNIT 2 ----
W([[8.5,17.2],[8.5,22.0]], 0.35)
W([[8.5,24.5],[8.5,27.36]], 0.35)           # gap y22-24.5 hall->living
W([[6.0,17.2],[6.0,27.36]], 0.35)
W([[8.5,22.0],[13.6,22.0]], 0.35)           # bed1 | living
W([[1.5,22.0],[6.0,22.0]], 0.35)            # bed2 | bed3
W([[6.0,20.0],[8.5,20.0]], 0.35)            # kitchen | hall
W([[6.0,24.5],[8.5,24.5]], 0.35)            # hall | bath1
W([[4.5,25.5],[4.5,27.36]], 0.35)          # wc | bed3
W([[4.5,25.5],[6.0,25.5]], 0.35)           # bed3 | wc
L(11.0,24.5,'living',2)
L(11.0,19.5,'bedroom',2)
L(4.3,19.5,'bedroom',2)
L(4.5,23.5,'bedroom',2)
L(7.0,18.5,'kitchen',2)
L(7.0,26.0,'bathroom',2)
L(5.2,26.5,'bathroom',2)
L(7.0,22.5,'corridor',2)
L(2.3,28.8,'storeroom',2)
D(10.0,27.36,0.95,'entrance')
D(11.0,22.0,0.8,'room')
D(6.0,21.0,0.8,'room')
D(6.0,23.0,0.8,'room')
D(7.0,20.0,0.8,'room')
D(7.0,24.5,0.8,'room')
D(5.2,25.5,0.8,'room')
D(3.0,27.36,0.8,'room')

# ---- UNIT 3 ----
W([[7.0,30.27],[7.0,37.44]], 0.2)
W([[5.0,30.27],[5.0,37.44]], 0.2)
W([[7.0,33.5],[12.4,33.5]], 0.2)           # bed1 | living
W([[1.5,33.5],[5.0,33.5]], 0.2)            # kitchen | bed2
W([[5.0,35.5],[7.0,35.5]], 0.2)            # hall | bath
L(5.5,28.8,'corridor',3)
L(9.5,35.5,'living',3)
L(9.5,32.0,'bedroom',3)
L(3.0,35.5,'bedroom',3)
L(3.0,32.0,'kitchen',3)
L(6.0,33.0,'corridor',3)
L(6.0,36.5,'bathroom',3)
D(8.2,28.8,0.95,'entrance')
D(10.0,33.5,0.8,'room')
D(5.0,34.5,0.8,'room')
D(5.0,32.0,0.8,'room')
D(7.0,32.0,0.8,'room')
D(7.0,35.0,0.8,'room')
D(6.0,35.5,0.8,'room')

# ---- UNIT 4 ----
W([[6.5,37.44],[6.5,44.49]], 0.3)
W([[4.5,37.44],[4.5,44.49]], 0.3)
W([[6.5,40.8],[11.6,40.8]], 0.3)           # bed1 | living
W([[0.0,40.0],[4.5,40.0]], 0.3)            # kitchen | bath
W([[0.0,42.5],[4.5,42.5]], 0.3)            # bath | storage
W([[0.4,44.49],[7.38,44.49]], 0.3)         # unit4 main north | bed2 west strip
D(5.5,44.49,0.8,'room')                    # hall -> bed2
L(9.0,42.5,'living',4)
L(9.0,39.0,'bedroom',4)
L(3.5,45.8,'bedroom',4)
L(2.7,38.7,'kitchen',4)
L(2.7,41.2,'bathroom',4)
L(2.7,43.5,'storeroom',4)
L(5.5,41.0,'corridor',4)
D(9.5,44.49,0.95,'entrance')
D(9.0,40.8,0.8,'room')
D(6.5,42.0,0.8,'room')
D(4.5,38.5,0.8,'room')
D(4.5,41.0,0.8,'room')
D(4.5,43.5,0.8,'room')
# bed2 west strip open to hall across y44.49 (no wall west of stair A)

# ---- UNIT 5 ----
W([[6.5,47.5],[6.5,51.5]], 0.2)            # living | kitchen
W([[0.0,51.5],[12.6,51.5]], 0.2)           # south rooms | hall (doors)
W([[0.0,53.0],[12.6,53.0]], 0.2)           # hall | bedrooms
W([[3.7,51.5],[3.7,53.0]], 0.2)            # wc | hall
W([[5.0,53.0],[5.0,57.5]], 0.2)            # bed3 | bed2
W([[8.5,53.0],[8.5,57.5]], 0.2)            # bed2 | bed1
W([[10.6,53.0],[10.6,55.0]], 0.2)          # bed1 | bath1
W([[10.6,55.0],[12.6,55.0]], 0.2)          # bath1 north
L(9.5,49.0,'living',5)
L(3.5,49.0,'kitchen',5)
L(8.0,52.2,'corridor',5)
L(9.5,55.5,'bedroom',5)
L(6.7,55.0,'bedroom',5)
L(3.4,55.0,'bedroom',5)
L(11.6,54.0,'bathroom',5)
L(2.8,52.2,'bathroom',5)
D(9.5,47.2,0.95,'entrance')
D(9.0,51.5,1.2,'room')
D(4.0,51.5,0.8,'room')
D(9.5,53.0,0.8,'room')
D(6.7,53.0,0.8,'room')
D(4.3,53.0,0.8,'room')
D(10.6,54.0,0.8,'room')
D(3.7,52.2,0.8,'room')

# ---------------- simulate ----------------
def build():
    inner = outline.buffer(-FACADE)
    solids, zero = list(cores), []
    for path, t in walls:
        if t == 0: zero.append(LineString(path))
        else: solids.append(LineString(path).buffer(t/2.0, cap_style=2))
    rem = inner.difference(unary_union(solids))
    faces = list(polygonize(unary_union([rem.boundary] + zero)))
    return faces

faces = build()
unit_area = defaultdict(float); unit_rooms = defaultdict(list); unlabelled = 0.0
for f in faces:
    lab = None
    for (x,y,typ,u) in labels:
        if f.contains(Point(x,y)): lab = (typ,u); break
    if lab is None:
        unlabelled += f.area
        if f.area > 0.3: print('UNLABELLED %.2f %s' % (f.area, tuple(round(v,2) for v in f.bounds)))
    else:
        typ,u = lab
        if u is not None:
            unit_area[u]+=f.area; unit_rooms[u].append((typ,round(f.area,2)))
        else: print('public corridor', round(f.area,2))
print('--- units ---')
for u in sorted(unit_area):
    tgt=data['programme'][u]['net_area']
    print(u,'net %.1f tgt %d ratio %.3f'%(unit_area[u],tgt,unit_area[u]/tgt), unit_rooms[u])
print('unlabelled %.2f coverage %.3f'%(unlabelled,(outline.area-unlabelled)/outline.area))
for f in faces:
    if f.bounds[1] > 37.4 and f.bounds[3] < 47.3 and f.bounds[0] < 7.4:
        lab=[(typ,u) for (x,y,typ,u) in labels if f.contains(Point(x,y))]
        print('U4face %.2f'%f.area, tuple(round(v,2) for v in f.bounds), lab)

json.dump({'facade':FACADE,
 'walls':[{'path':[[round(x,2),round(y,2)] for x,y in p],'thickness':t} for p,t in walls],
 'labels':[{'at':[x,y],'type':typ,**({'unit':u} if u is not None else {})} for x,y,typ,u in labels],
 'doors':[{'at':[x,y],'width':w,'kind':k} for x,y,w,k in doors]}, open('layout.json','w'), indent=1)
