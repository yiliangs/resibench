import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
ox, oy = 21.55, 0.0
dx, dy = -21.55, 25.83
L = math.hypot(dx, dy); ux, uy = dx/L, dy/L; vx, vy = uy, -ux
def tl(p):
    x,y=p[0]-ox,p[1]-oy; return (x*ux+y*uy, x*vx+y*vy)
def XY(p):
    u,v=p; return (round(ox+u*ux+v*vx,2), round(oy+u*uy+v*vy,2))
outline_l = Polygon([tl(p) for p in data['outline']])
cores_l = [Polygon([tl(p) for p in c['polygon']]) for c in data['cores']]
FAC=0.3
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def Lab(p,t,u=None): labels.append((p,t,u))
def D(p,w,k): doors.append((p,w,k))
for c in cores_l:
    b=c.buffer(0.075, join_style=2)
    pts=[(round(x,3),round(y,3)) for x,y in b.exterior.coords]
    W(pts,0.15)

# ---------- PUBLIC ----------
W([(6.6,4.9),(10.6,4.9)],0.2); W([(23.1,4.9),(25.9,4.9)],0.2)
W([(6.6,4.9),(6.6,6.46)],0.2); W([(10.6,4.9),(10.6,6.46)],0.2)
W([(23.1,4.9),(23.1,6.54)],0.2); W([(25.9,4.9),(25.9,6.54)],0.2)
W([(6.6,6.46),(6.6,13.9)],0.2); W([(7.8,6.46),(7.8,13.9)],0.2)
W([(25.86,6.54),(25.86,10.0)],0.2); W([(27.06,6.54),(27.06,10.0)],0.2); W([(25.86,10.0),(27.06,10.0)],0.2)
W([(25.9,6.54),(27.06,6.54)],0.2)
W([(7.8,6.46),(8.29,6.46)],0.2); W([(10.02,6.46),(10.6,6.46)],0.2)
W([(23.1,6.54),(23.7,6.54)],0.2); W([(25.27,6.54),(25.9,6.54)],0.2)
Lab((8.6,5.6),'corridor'); Lab((7.2,8.2),'corridor'); Lab((7.2,12.0),'corridor')
Lab((24.5,5.6),'corridor'); Lab((26.46,8.2),'corridor')
# stair doors (lobby/strip -> stair core ring)
D((7.8,9.2),1.0,'room'); D((25.86,9.2),1.0,'room')
# lift doors
D((9.5,6.395),0.9,'room'); D((24.2,6.465),0.9,'room')

# ---------- UNIT 1 (left cap u0-10.4) ----------
U1=10.4
W([(U1,0),(U1,4.9)],0.2)
W([(0,3.7),(3.3,3.7)],0.0); W([(3.3,3.7),(U1,3.7)],0.1)
W([(6.6,0),(6.6,3.7)],0.1)
W([(3.3,3.7),(3.3,13.9)],0.1)
W([(4.5,4.9),(4.5,13.9)],0.1)
W([(4.5,4.9),(6.6,4.9)],0.1)
W([(0,6.5),(3.3,6.5)],0.1)
W([(4.5,7.0),(6.6,7.0)],0.1)
W([(4.5,8.6),(6.6,8.6)],0.1)
Lab((2.0,2.0),'living',1); Lab((8.3,1.8),'bedroom',1)
Lab((7.0,4.3),'corridor',1); Lab((3.9,9.0),'corridor',1)
Lab((1.6,5.0),'kitchen',1); Lab((1.6,10.0),'bedroom',1)
Lab((5.5,6.0),'bathroom',1); Lab((5.5,7.8),'bathroom',1); Lab((5.5,11.5),'bedroom',1)
D((8.3,4.9),1.0,'entrance')
D((5.0,3.7),0.9,'room'); D((8.3,3.7),0.8,'room')
D((3.3,10.0),0.8,'room'); D((4.5,6.0),0.8,'room'); D((4.5,7.8),0.8,'room'); D((4.5,11.5),0.8,'room')

# ---------- UNIT 2 (lower middle u10-27 v0-6.44) ----------
W([(27,0),(27,6.44)],0.2)
W([(10.4,6.30),(23.1,6.30)],0.2); W([(25.9,6.30),(27,6.30)],0.2)
W([(16,0),(16,4.9)],0.1)
W([(16,3.7),(27,3.7)],0.1)
W([(16,4.9),(27,4.9)],0.1)
W([(19.5,-2.1),(19.5,3.7)],0.1); W([(23,0),(23,3.7)],0.1)
W([(19.5,4.9),(19.5,6.44)],0.1); W([(21.8,4.9),(21.8,6.44)],0.1); W([(23.1,4.9),(23.1,6.44)],0.1)
W([(16,4.9),(16,6.44)],0.0)   # kitchen open to living
Lab((13.0,3.0),'living',2); Lab((17.7,1.8),'bedroom',2); Lab((21.2,1.8),'bedroom',2); Lab((25.0,1.8),'bedroom',2)
Lab((21.0,4.3),'corridor',2); Lab((17.7,5.6),'kitchen',2); Lab((20.6,5.6),'bathroom',2); Lab((22.4,5.6),'bathroom',2); Lab((26.4,5.6),'storeroom',2)
D((24.5,4.9),1.0,'entrance')
D((16,4.3),0.9,'room'); D((17.7,3.7),0.8,'room'); D((21.2,3.7),0.8,'room'); D((25,3.7),0.8,'room')
D((20.6,4.9),0.8,'room'); D((22.4,4.9),0.8,'room'); D((26.4,4.9),0.8,'room')

# ---------- UNIT 0 (upper middle u10.7-23.0 v6.775-13.9) ----------
W([(10.7,6.775),(10.7,13.9)],0.2)
W([(23.0,6.775),(23.0,13.9)],0.2)
W([(10.7,6.775),(23.0,6.775)],0.2)
W([(10.7,8.27),(23.0,8.27)],0.1)     # lower-row top (L-bar sits above this line)
W([(10.7,9.47),(23.0,9.47)],0.1)     # corridor top
W([(13.5,6.775),(13.5,8.27)],0.1)     # bath|storage
W([(20.6,6.775),(20.6,8.27)],0.1)     # kitchen|WC
W([(14.0,9.47),(14.0,13.9)],0.1)      # B1|B2
W([(17.3,9.47),(17.3,15.1)],0.1)      # B2|living
Lab((12.1,7.5),'bathroom',0); Lab((15.0,7.5),'storeroom',0); Lab((18.5,7.5),'kitchen',0); Lab((21.8,7.5),'bathroom',0)
Lab((15.0,8.9),'corridor',0)
Lab((12.3,11.7),'bedroom',0); Lab((15.6,11.7),'bedroom',0); Lab((20.0,11.7),'living',0)
D((23.0,8.9),1.0,'entrance')
D((12.1,8.27),0.8,'room'); D((14.0,8.27),0.8,'room'); D((18.5,8.27),0.8,'room'); D((21.8,8.27),0.8,'room')
D((12.3,9.47),0.8,'room'); D((15.6,9.47),0.8,'room'); D((20.0,9.47),0.9,'room')

# ---------- UNIT 3 (right cap u27-33.66) ----------
W([(27,6.44),(27,6.54)],0.2)
W([(27.06,6.54),(27.06,13.9)],0.2)
W([(30.5,-2.1),(30.5,13.9)],0.1)
W([(27,4.8),(33.66,4.8)],0.1)
W([(30.5,7.5),(33.66,7.5)],0.1)
W([(28.2,4.8),(28.2,13.9)],0.1)
W([(28.2,7.5),(30.5,7.5)],0.1)
W([(28.2,10.0),(30.5,10.0)],0.1)
Lab((28.7,2.4),'living',3); Lab((32.0,2.4),'bedroom',3)
Lab((27.6,7.0),'corridor',3); Lab((29.3,6.0),'kitchen',3)
Lab((29.3,8.7),'storeroom',3); Lab((29.3,12.0),'dining',3)
Lab((32.0,6.0),'bathroom',3); Lab((32.0,11.0),'bedroom',3)
D((27.06,7.0),1.0,'entrance')
D((27.6,4.8),0.9,'room'); D((30.5,2.4),0.8,'room')
D((28.2,6.0),0.8,'room'); D((30.5,6.0),0.8,'room')
D((28.2,8.7),0.8,'room'); D((28.2,12.0),0.8,'room'); D((30.5,11.0),0.8,'room')

out={"facade":FAC,
     "walls":[{"path":[XY(p) for p in path],"thickness":t} for path,t in walls],
     "labels":[{"at":XY(p),"type":t,**({"unit":u} if u is not None else {})} for p,t,u in labels],
     "doors":[{"at":XY(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'))

from shapely.ops import polygonize
inner = outline_l.buffer(-FAC)
facade_band = outline_l.difference(inner)
wall_union = unary_union([LineString(path).buffer(t/2, cap_style=2) for path,t in walls if t>0])
core_union = unary_union(cores_l)
rooms_region = outline_l.difference(unary_union([facade_band, wall_union, core_union]))
zero_lines = [LineString(path) for path,t in walls if t==0]
linework = unary_union([rooms_region.boundary] + zero_lines)
faces = [g for g in polygonize(linework)]
res={}; unlabeled=[]
for f in faces:
    if f.area<0.05: continue
    lab=None
    for p,t,u in labels:
        if f.contains(Point(p)): lab=(t,u); break
    if lab is None: unlabeled.append((round(f.area,2), tuple(round(x,1) for x in f.centroid.coords[0]))); continue
    res[lab]=res.get(lab,0)+f.area
unit_net={}
for (t,u),a in res.items():
    if u is not None and t!='balcony': unit_net[u]=unit_net.get(u,0)+a
print('UNIT NET:', {u:round(unit_net.get(u,0),1) for u in range(4)}, 'targets 81/99/99/83')
print('public:', round(sum(a for (t,u),a in res.items() if u is None),1))
print('unlabeled:', len(unlabeled), 'total', round(sum(x[0] for x in unlabeled),1))
print('coverage ~', round((outline_l.area-sum(x[0] for x in unlabeled))/outline_l.area*100,1),'%')
for (t,u),a in sorted(res.items(), key=lambda x:(str(x[0][1]),x[0][0])): print(' ',t,u,round(a,1))
print('UNLABELED', unlabeled)
