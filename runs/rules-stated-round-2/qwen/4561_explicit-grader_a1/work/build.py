import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from geom import to_global, to_local, DATA

FAC=0.3; TI=0.10; TD=0.20
rooms=[]   # (unit, type, polygon_local, label_local_or_None)
walls=[]; doors=[]
def R(u,t,a,b,c,d,lab=None): rooms.append((u,t,box(a,b,c,d),lab))
def P(u,t,pts,lab=None): rooms.append((u,t,Polygon(pts),lab))
def W(p,t): walls.append((p,t))
def D(u,v,w,k): doors.append(((u,v),w,k))

CORR=[(7.27,9.52,14.37,10.82),(21.92,9.52,29.00,10.82),
      (7.27,6.03,12.90,7.41),(23.38,6.03,29.00,7.41)]

# ===== N0 unit0 (3.5,63): deep u[0,7.27] v[6.03,14.07] + strip bed2 + balcony =====
R(0,'bedroom',0,9.5,3.6,14.07)            # bed1
R(0,'living',3.6,9.5,7.27,14.07)
R(0,'bathroom',0,6.03,3.6,9.5)
R(0,'kitchen',5.0,7.6,7.27,9.5)           # open to living
P(0,'corridor',[(3.6,6.03),(7.27,6.03),(7.27,7.6),(5.0,7.6),(5.0,9.5),(3.6,9.5)],(4.3,6.8))
R(0,'bedroom',7.27,10.82,11.5,14.07)      # bed2
R(0,'balcony',11.5,10.82,14.37,14.07)
W([(0,9.5),(3.6,9.5)],TI)                 # bed1|bath
W([(3.6,6.03),(3.6,9.5)],TI)              # bath|hall
W([(3.6,9.5),(3.6,14.07)],TI)             # bed1|living
W([(5.0,7.6),(5.0,9.5)],TI)               # hall|kitchen
W([(5.0,7.6),(7.27,7.6)],TI)              # kitchen|hall south band
W([(5.0,9.5),(7.27,9.5)],0)               # kitchen open living
W([(3.6,9.5),(5.0,9.5)],0)                # hall open living
W([(7.27,10.82),(7.27,14.07)],TI)         # living|bed2
W([(11.5,10.82),(11.5,14.07)],TI)         # bed2|balcony
D(7.27,6.8,0.95,'entrance')
D(3.6,8.5,0.9,'room')                     # bath|hall
D(5.0,8.5,0.9,'room')                     # kitchen|hall
D(3.6,11.0,0.9,'room')                    # bed1|living
D(7.27,11.8,0.9,'room')                   # bed2|living
D(11.5,12.3,0.9,'room')                   # balcony|bed2

# ===== N1 unit2 (2.5,53): u[14.37,21.92] v[6.03,14.07] =====
R(2,'living',14.37,9.7,18.2,14.07)
R(2,'bedroom',18.2,9.7,21.92,14.07)       # bed1
R(2,'kitchen',14.37,7.3,16.9,9.7)         # open to living
R(2,'bathroom',18.2,6.03,21.92,9.7)
P(2,'corridor',[(14.37,6.03),(18.2,6.03),(18.2,9.7),(16.9,9.7),(16.9,7.3),(14.37,7.3)],(15.0,6.7))
W([(14.37,9.7),(16.9,9.7)],0)             # kitchen open living
W([(16.9,9.7),(18.2,9.7)],0)              # hall open living
W([(18.2,9.7),(21.92,9.7)],TI)            # bed1|bath
W([(18.2,6.03),(18.2,9.7)],TI)            # hall|bath
W([(16.9,7.3),(16.9,9.7)],TI)             # kitchen|hall
W([(14.37,7.3),(16.9,7.3)],TI)            # kitchen|hall south
W([(18.2,9.7),(18.2,14.07)],TI)           # living|bed1
D(14.37,6.8,0.95,'entrance')              # onto B1 stair1
D(16.9,8.5,0.9,'room')                    # kitchen|hall
D(18.2,8.5,0.9,'room')                    # bath|hall
D(18.2,11.0,0.9,'room')                   # bed1|living

# ===== N2 unit5 (3.5,63): deep u[29,36.4] + strip bed2 + balcony (mirror N0) =====
R(5,'bedroom',32.8,9.5,36.4,14.07)
R(5,'living',29,9.5,32.8,14.07)
R(5,'bathroom',32.8,6.03,36.4,9.5)
R(5,'kitchen',29,7.6,31.4,9.5)            # open to living
P(5,'corridor',[(29,6.03),(32.8,6.03),(32.8,9.5),(31.4,9.5),(31.4,7.6),(29,7.6)],(32.1,6.8))
R(5,'bedroom',24.9,10.82,29,14.07)
R(5,'balcony',21.92,10.82,24.9,14.07)
W([(32.8,9.5),(36.4,9.5)],TI)
W([(32.8,6.03),(32.8,9.5)],TI)
W([(32.8,9.5),(32.8,14.07)],TI)
W([(31.4,7.6),(31.4,9.5)],TI)
W([(29,7.6),(31.4,7.6)],TI)
W([(29,9.5),(31.4,9.5)],0)
W([(31.4,9.5),(32.8,9.5)],0)
W([(29,10.82),(29,14.07)],TI)
W([(24.9,10.82),(24.9,14.07)],TI)
D(29,6.8,0.95,'entrance')                 # onto P2
D(32.8,8.5,0.9,'room')
D(31.4,8.5,0.9,'room')
D(32.8,11.0,0.9,'room')
D(29,11.8,0.9,'room')
D(24.9,12.3,0.9,'room')

# ===== S0 unit1 (3.5,70): u[0,12.9] v[0,6.03] =====
R(1,'bedroom',0,0,3.5,6.03)               # bed1 full depth west
R(1,'living',3.5,0,8.6,4.2)
R(1,'kitchen',3.5,4.2,8.6,6.03)           # open to living
R(1,'bedroom',8.6,0,12.9,3.0)             # bed2
R(1,'corridor',8.6,3.0,10.4,6.03)         # hall
R(1,'bathroom',10.4,3.0,12.9,6.03)
W([(3.5,0),(3.5,6.03)],TI)
W([(3.5,4.2),(8.6,4.2)],0)
W([(8.6,0),(8.6,6.03)],TI)
W([(8.6,3.0),(12.9,3.0)],TI)
W([(10.4,3.0),(10.4,6.03)],TI)
D(9.5,6.03,0.95,'entrance')               # onto P1
D(3.5,2.0,0.9,'room')                     # bed1|living
D(8.6,3.6,0.9,'room')                     # living|hall
D(9.5,3.0,0.9,'room')                     # bed2|hall
D(10.4,4.5,0.9,'room')                    # bath|hall
D(8.6,5.0,0.9,'room')                     # kitchen|hall

# ===== S1 unit4 (2.5,53): u[12.9,22.85] v[0,6.03] =====
R(4,'living',12.9,0,19.4,3.8)
R(4,'kitchen',17.0,3.8,19.4,6.03)         # open to living
R(4,'corridor',12.9,3.8,14.5,6.03)        # hall
R(4,'bathroom',14.5,3.8,17.0,6.03)
R(4,'bedroom',19.4,0,22.85,6.03)          # bed1 full depth east
W([(12.9,3.8),(17.0,3.8)],TI)
W([(17.0,3.8),(17.0,6.03)],TI)
W([(14.5,3.8),(14.5,6.03)],TI)
W([(19.4,0),(19.4,6.03)],TI)
W([(17.0,3.8),(19.4,3.8)],0)
D(13.6,6.03,0.95,'entrance')              # onto B1 stair1
D(14.5,4.9,0.9,'room')                    # bath|hall
D(19.4,2.0,0.9,'room')                    # bed1|living
D(13.7,3.8,0.9,'room')                    # living|hall

# ===== S2 unit3 (3.5,70): u[22.85,36.4] v[0,6.03] =====
R(3,'bedroom',22.85,0,26.3,6.03,(24.3,2.5))   # bed1 (shaft in north part)
R(3,'living',26.3,0,32.9,3.8)
R(3,'bedroom',32.9,0,36.4,6.03)              # bed2 full depth east
R(3,'corridor',26.3,3.8,28.5,6.03,(27.9,5.3))# hall (shaft east part)
R(3,'bathroom',28.5,3.8,31.0,6.03)
R(3,'kitchen',31.0,3.8,32.9,6.03)            # open to living
W([(26.3,0),(26.3,6.03)],TI)
W([(26.3,3.8),(31.0,3.8)],TI)
W([(32.9,0),(32.9,6.03)],TI)
W([(28.5,3.8),(28.5,6.03)],TI)
W([(31.0,3.8),(31.0,6.03)],TI)
W([(31.0,3.8),(32.9,3.8)],0)                 # kitchen open living
D(27.6,6.03,0.95,'entrance')                 # onto P2
D(26.3,2.0,0.9,'room')                       # bed1|living
D(27.6,3.8,0.9,'room')                       # living|hall
D(28.5,4.9,0.9,'room')                       # bath|hall
D(32.9,2.0,0.9,'room')                       # bed2|living

# ===== demising / boundary walls =====
W([(12.9,0),(12.9,6.03)],TD)
W([(22.85,0),(22.85,6.03)],TD)
W([(0,6.03),(36.4,6.03)],TD)
W([(7.27,6.03),(7.27,10.82)],TD)
W([(7.27,10.82),(14.37,10.82)],TD)
W([(14.37,10.82),(14.37,14.07)],TD)
W([(14.37,6.03),(14.37,10.82)],TD)
W([(21.92,6.03),(21.92,14.07)],TD)
W([(21.92,10.82),(29,10.82)],TD)
W([(29,6.03),(29,10.82)],TD)
W([(12.9,6.03),(12.9,7.41)],TD)
W([(23.38,6.03),(23.38,7.41)],TD)
W([(25.56,4.30),(27.21,4.30),(27.21,4.51),(25.56,4.51),(25.56,4.30)],TD)

def g(p):
    x,y=to_global(p); return [round(x,2),round(y,2)]

labels=[]
for u,t,poly,lab in rooms:
    pt=lab if lab else (poly.representative_point().x,poly.representative_point().y)
    labels.append({"at":g(pt),"type":t,"unit":u})
for a,b,c,d in CORR:
    labels.append({"at":g(((a+c)/2,(b+d)/2)),"type":"corridor"})
out={"facade":FAC,
     "walls":[{"path":[g(p) for p in pts],"thickness":t} for pts,t in walls],
     "labels":labels,
     "doors":[{"at":g(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))

# ---- net area estimate ----
slab=Polygon([to_local(p) for p in DATA['outline']])
facade_band=slab.difference(slab.buffer(-FAC))
wb=[facade_band]+[LineString(pts).buffer(t/2,cap_style=2) for pts,t in walls if t>0]
wband=unary_union(wb)
cores=[Polygon([to_local(p) for p in (c['polygon'] if isinstance(c['polygon'],list) else c['polygon']['exterior'])]) for c in DATA['cores']]
tot={}
for u,t,poly,lab in rooms:
    p=poly.difference(wband)
    for cp in cores: p=p.difference(cp)
    if t!='balcony': tot[u]=tot.get(u,0)+p.area
print("net totals:",{k:round(v,1) for k,v in sorted(tot.items())})
print("targets :",{p['unit_index']:p['net_area'] for p in DATA['programme']})
