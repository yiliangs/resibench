import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
TH = 17.5
C, S = math.cos(math.radians(TH)), math.sin(math.radians(TH))
DX, DY = 2.85, -5.73   # X = u + 2.85 ; Y = v - 5.73

def to_orig(p):
    u, v = p[0] - DX, p[1] - DY
    return (C*u + S*v, -S*u + C*v)

def to_design(p):
    x, y = p
    return (C*x - S*y + DX, S*x + C*y + DY)

OUT_D = Polygon([to_design(p) for p in DATA['outline']])
CORES_D = [Polygon([to_design(p) for p in c['polygon']]) for c in DATA['cores']]

FACADE = 0.35
T_DEM = 0.20      # demising / core walls
T_INT = 0.12      # internal partitions

walls = []   # (path_design, thickness)
labels = []  # (point_design, type, unit)
doors = []   # (point_design, width, kind)

def W(path, t=T_INT):
    walls.append((path, t))

def L(pt, typ, unit=None):
    labels.append((pt, typ, unit))

def D(pt, width, kind):
    doors.append((pt, width, kind))

# ---------------------------------------------------------------- core sealing
stair = CORES_D[2]
# staircase boundary except the south edge (open to public corridor)
W([(9.89,7.75),(11.67,7.76),(11.68,13.86),(14.26,13.86),(14.25,8.06),(17.03,8.06),(17.03,6.49)], T_DEM)
# elevator ring
ev = list(CORES_D[3].exterior.coords)
W(ev, T_DEM)
# shaft rings
for i in (0,1):
    W(list(CORES_D[i].exterior.coords), 0.15)

# ---------------------------------------------------------------- main lines
# unit2 east wall  X = 9.89
W([(9.89,4.80),(9.89,9.60)], T_DEM)
W([(9.89,9.50),(9.89,13.46)], T_INT)
D((9.89,11.60), 0.85, 'room')          # bedroom B -> nook storeroom
D((9.89,5.50), 1.00, 'entrance')       # unit2 entrance from corridor west end
# unit0 / unit2 + unit0 / corridor   Y = 4.80
W([(0.00,4.80),(17.03,4.80)], T_DEM)
D((12.00,4.80), 1.00, 'entrance')      # unit0 entrance
# unit1 west wall X = 17.03
W([(17.03,1.17),(17.03,8.06)], T_DEM)
D((17.03,5.50), 1.00, 'entrance')      # unit1 entrance
W([(17.03,7.90),(17.03,13.46)], T_INT)
D((17.03,11.00), 0.85, 'room')         # bedroom3 -> living of unit1

# ---------------------------------------------------------------- UNIT 0
# bedroom | hall/bath/kitchen
W([(5.05,0.00),(5.05,4.80)], T_INT)
D((5.05,2.20), 0.85, 'room')
# hall south wall (bath + kitchen above)
W([(5.05,2.95),(9.45,2.95)], T_INT)
D((6.00,2.95), 0.85, 'room')           # bath
D((8.20,2.95), 0.85, 'room')           # kitchen
# bath | kitchen
W([(7.05,2.95),(7.05,4.80)], T_INT)
# kitchen/hall | living
W([(9.45,1.17),(9.45,4.80)], T_INT)
D((9.45,2.20), 0.85, 'room')
L((3.00,3.00),'bedroom',0)
L((6.50,2.20),'corridor',0)
L((6.00,3.90),'bathroom',0)
L((8.30,3.90),'kitchen',0)
L((13.00,3.00),'living',0)

# ---------------------------------------------------------------- UNIT 2
# living main | hall  (X 5.65) from Y 6.35 up
W([(5.65,6.35),(5.65,13.46)], T_INT)
D((5.65,8.00), 0.85, 'room')           # living -> hall  (actually open? door)
D((5.65,9.80), 0.85, 'room')           # bedroom A -> hall
# living arm north wall  Y = 6.35  (kitchen above; hall part is open)
W([(7.05,6.35),(9.89,6.35)], T_INT)
# hall | kitchen/bath  X = 7.05
W([(7.05,6.35),(7.05,10.25)], T_INT)
D((7.05,7.40), 0.85, 'room')           # kitchen
D((7.05,9.40), 0.85, 'room')           # bathroom
# kitchen | bath  Y = 8.65
W([(7.05,8.65),(9.89,8.65)], T_INT)
# bath / hall | bedroom B  Y = 10.25
W([(5.65,10.25),(9.89,10.25)], T_INT)
D((6.30,10.25), 0.85, 'room')          # bedroom B -> hall
# living | bedroom A  Y = 9.25
W([(1.16,9.25),(5.65,9.25)], T_INT)
# living arm / hall : zero thickness open connection at Y 6.35 for X 5.65..7.05
W([(5.65,6.35),(7.05,6.35)], 0.0)
L((3.20,7.00),'living',2)
L((6.35,8.50),'corridor',2)
L((8.50,7.50),'kitchen',2)
L((8.50,9.50),'bathroom',2)
L((3.20,11.30),'bedroom',2)
L((8.00,11.80),'bedroom',2)
L((10.70,12.30),'storeroom',2)
L((13.00,5.60),'corridor')

# ---------------------------------------------------------------- UNIT 1
# bedroom2 north wall  Y = 4.45
W([(17.03,4.45),(24.71,4.45)], T_INT)
D((17.90,4.45), 0.85, 'room')
# hall A | kitchen  X = 18.65 (only below hall B)
W([(18.65,4.45),(18.65,6.25)], T_INT)
D((18.65,5.30), 0.85, 'room')
# kitchen / bath1 north wall  Y = 6.25  (hall B above)
W([(18.65,6.25),(25.86,6.25)], T_INT)
D((23.00,6.25), 0.85, 'room')          # bath1
# kitchen | bath1  X = 21.65
W([(21.65,4.45),(21.65,6.25)], T_INT)
# hall north wall  Y = 7.55
W([(17.03,7.55),(24.71,7.55)], T_INT)
D((17.90,7.55), 0.85, 'room')          # hall -> living
D((23.00,7.55), 0.85, 'room')          # hall -> bedroom1
# living | bedroom1  X = 21.65
W([(21.65,7.55),(21.65,13.46)], T_INT)
# bedroom2 | bath2/storeroom  X = 21.65
W([(21.65,1.17),(21.65,4.45)], T_INT)
D((21.65,2.40), 0.85, 'room')          # bath2
D((21.65,3.90), 0.85, 'room')          # storeroom
# bath2 | storeroom  Y = 3.35
W([(21.65,3.35),(24.71,3.35)], T_INT)
L((17.90,5.80),'corridor',1)
L((19.00,11.00),'living',1)
L((20.00,5.30),'kitchen',1)
L((23.00,10.50),'bedroom',1)
L((19.00,2.90),'bedroom',1)
L((15.60,11.00),'bedroom',1)
L((23.20,5.30),'bathroom',1)
L((23.00,2.30),'bathroom',1)
L((23.00,3.90),'storeroom',1)

# ---------------------------------------------------------------- emit
def r2(p):
    q = to_orig(p)
    return [round(q[0],2), round(q[1],2)]

out = {
 'facade': FACADE,
 'walls': [{'path':[r2(p) for p in path], 'thickness': t} for path,t in walls],
 'labels': [{'at': r2(pt), 'type': typ, **({'unit':u} if u is not None else {})} for pt,typ,u in labels],
 'doors': [{'at': r2(pt), 'width': w, 'kind': k} for pt,w,k in doors],
}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)

# ---------------------------------------------------------------- self check
def band(path, t):
    ls = LineString(path)
    if t <= 0: t = 0.002
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

fac = OUT_D.difference(OUT_D.buffer(-FACADE))
wb = unary_union([band(p,t) for p,t in walls])
free = OUT_D.difference(fac).difference(wb)
for c in CORES_D:
    free = free.difference(c)
parts = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area > 0.02]
print('n parts', len(parts), 'free area %.2f'%sum(p.area for p in parts))
assigned = {}
for pt,typ,u in labels:
    hit = [i for i,p in enumerate(parts) if p.contains(Point(pt))]
    if len(hit)!=1:
        print('LABEL PROBLEM', pt, typ, u, hit)
    else:
        assigned[hit[0]] = (typ,u)
tot = {}
for i,p in enumerate(parts):
    if i in assigned:
        typ,u = assigned[i]
        print(f'{typ:10s} u={u} area={p.area:6.2f}  bounds={tuple(round(v,2) for v in p.bounds)}')
        if u is not None and typ!='balcony':
            tot[u] = tot.get(u,0)+p.area
    else:
        print(f'UNUSED area={p.area:6.2f} bounds={tuple(round(v,2) for v in p.bounds)}')
print('net per unit', {k:round(v,2) for k,v in sorted(tot.items())})
for prog in DATA['programme']:
    u=prog['unit_index']; tgt=prog['net_area']
    print(f"unit {u}: net {tot.get(u,0):.2f} target {tgt} dev {100*(tot.get(u,0)/tgt-1):+.1f}%")
cov = sum(p.area for i,p in enumerate(parts) if i in assigned)
allcov = unary_union([fac, wb]+CORES_D+[p for i,p in enumerate(parts) if i in assigned])
print('coverage %.2f%%'%(100*allcov.area/OUT_D.area))
corr = sum(p.area for i,p in enumerate(parts) if i in assigned and assigned[i][0]=='corridor' and assigned[i][1] is None)
print('public corridor area', corr)
