from base import *
import json,sys
from shapely.geometry import MultiPolygon
from shapely.ops import polygonize
F=0.3
D=0.2; P=0.12
walls=[];labels=[];doors=[]
def W(path,t=P): walls.append((path,t))
def L(at,typ,unit=None): labels.append((at,typ,unit))
def DR(at,w=0.8,kind='room'): doors.append((at,w,kind))
# ---------- NORTH corridor ----------
W([(19.96,12.21),(32.66,12.21)],D)
W([(22.9,12.21),(22.9,8.07)],D)
W([(19.96,8.07),(31.62,8.07)],D)
L((28.5,11.5),'corridor'); 
# ---------- A (unit 0, 4.5) ----------
A=0
W([(19.44,13.71),(23.5,13.71),(23.5,17.33)])
W([(27.5,13.71),(24.9,13.71),(24.9,17.33)])
W([(19.3,17.33),(27.5,17.33)])
W([(27.5,12.21),(27.5,21.0)])
W([(29.55,12.21),(29.55,14.85),(32.66,14.85)])
W([(24.9,15.5),(27.5,15.5)])
L((21.4,10.2),'bedroom',A); L((21.5,15.5),'bedroom',A); L((24.5,18.6),'bedroom',A)
L((22.0,12.9),'corridor',A); L((26.2,14.6),'bathroom',A); L((26.2,16.4),'bathroom',A)
L((30.5,17.5),'living',A); L((31.0,13.5),'kitchen',A)
DR((26.3,12.21),1.0,'entrance'); DR((21.45,12.21)); DR((22.6,13.71)); DR((24.2,17.33))
DR((24.9,14.6),0.7); DR((24.9,16.4),0.7); DR((27.5,13.0),0.9); DR((29.55,13.5))
# ---------- B (unit 2, 3.5) ----------
B=2; SPL=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
W([(21.4,SPL),(29.6,SPL),(29.6,-0.7),(31.62,-0.7)],0.25)
W([(22.9,8.07),(22.9,2.06),(21.4,2.06)])
W([(19.48,4.1),(22.9,4.1)])
W([(24.4,8.07),(24.4,4.95)])
W([(22.9,4.95),(24.4,4.95)],0)
W([(24.4,4.95),(31.62,4.95)])
W([(26.55,8.07),(26.55,4.95)])
L((21.4,6.0),'bedroom',B); L((21.3,3.0),'kitchen',B); L((23.65,6.5),'corridor',B)
L((25.5,6.5),'bathroom',B); L((29,6.5),'bedroom',B); L((27,2.5),'living',B)
DR((23.65,8.07),1.0,'entrance'); DR((22.9,6.0)); DR((24.4,6.6),0.7); DR((22.9,3.0)); DR((28.5,4.95))
# ---------- SOUTH corridor ----------
W([(18.43,-9.01),(30.12,-9.01)],D)
W([(20.94,-9.01),(20.94,-15.1)],D)
W([(20.94,-13.13),(31.11,-13.13)],D)
W([(22.745,-11.23),(22.745,-9.66)],0.15)
L((27,-12.4),'corridor')
# ---------- C (unit 3, 3.5) ----------
C=3
W([(20.94,-9.01),(20.94,-2.81),(19.9,-2.81)])
W([(20.94,-4.35),(22.49,-4.35)],0)
W([(22.49,-9.01),(22.49,-4.35),(25.05,-4.35)])
W([(22.49,-6.55),(25.05,-6.55)])
W([(25.05,-9.01),(25.05,-4.95),(30.12,-4.95)])
W([(25.05,-4.95),(25.05,-4.35)])
L((19.7,-6.5),'bedroom',C); L((21.7,-7.0),'corridor',C); L((23.8,-7.8),'bathroom',C)
L((23.8,-5.4),'kitchen',C); L((27.5,-7.0),'bedroom',C); L((26,-2.5),'living',C)
DR((21.69,-9.01),1.0,'entrance'); DR((20.94,-6.0)); DR((22.49,-7.6),0.7); DR((22.49,-5.4)); DR((27.5,-4.95))
# ---------- D (unit 1, 4.5) ----------
U=1
W([(17.87,-15.1),(20.94,-15.1)])
W([(20.94,-15.1),(22.44,-15.1)],0)
W([(22.44,-13.13),(22.44,-15.5)])
W([(22.44,-15.5),(26.85,-15.5)])
W([(24.65,-13.13),(24.65,-15.5)])
W([(26.85,-13.13),(26.85,-21.78)])
W([(26.85,-16.65),(31.11,-16.65)])
W([(26.85,-18.45),(28.55,-18.45),(28.55,-16.65)])
L((19.7,-12),'bedroom',U); L((21.7,-14.2),'corridor',U); L((23.5,-14.3),'bathroom',U)
L((25.7,-14.3),'kitchen',U); L((29,-15),'bedroom',U); L((29.5,-19),'bedroom',U)
L((27.7,-17.5),'bathroom',U); L((22,-18),'living',U)
W([(25.67,-17.77),(26.24,-17.77),(26.24,-17.46),(25.67,-17.46),(25.67,-17.77)])
DR((21.74,-13.13),1.0,'entrance'); DR((20.94,-14.2)); DR((22.44,-14.3),0.7); DR((25.7,-15.5))
DR((26.85,-16.05)); DR((26.85,-19.5)); DR((27.7,-18.45),0.7)

# ---------- analysis ----------
def wpoly(path,t):
    if t==0: return LineString(path).buffer(0.005,cap_style=2,join_style=2)
    return LineString(path).buffer(t/2,cap_style=2,join_style=2)
inner=OUT.buffer(-F,join_style=2)
cores=unary_union([p for _,p in CORES])
wu=unary_union([wpoly(p,t) for p,t in walls])
free=inner.difference(cores).difference(wu)
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
res={}
used=set()
for at,typ,u in labels:
    pt=Point(at); hit=[i for i,g in enumerate(parts) if g.contains(pt)]
    if not hit: print('LABEL MISS',at,typ,u); continue
    i=hit[0]
    if i in used: print('DUP',at,typ,u)
    used.add(i); res.setdefault(u,[]).append((typ,round(parts[i].area,2),parts[i]))
for i,g in enumerate(parts):
    if i not in used and g.area>0.05: print('unlabeled',round(g.area,2),[round(c,2) for c in g.centroid.coords[0]])
tot=0
for u,rs in res.items():
    s=sum(a for t,a,_ in rs if t!='balcony')
    print('unit',u,round(s,1),[(t,a) for t,a,_ in rs])
labeled=sum(g.area for i,g in enumerate(parts) if i in used)
print('cover',(labeled+wu.intersection(inner).area+cores.area+(OUT.area-inner.area))/OUT.area)
print('corr share', sum(a for t,a,_ in res[None])/512)
# output world
def r(p): q=bw(p); return [round(q[0],2),round(q[1],2)]
out={"facade":F,"walls":[{"path":[r(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict({"at":r(at),"type":typ},**({"unit":u} if u is not None else {})) for at,typ,u in labels],
 "doors":[{"at":r(at),"width":w,"kind":k} for at,w,k in doors]}
json.dump(out,open('layout.json','w'))
import math as _m
for u,rs in res.items():
    for t,a,g in rs:
        if t in('bedroom','living','kitchen'):
            mr=g.minimum_rotated_rectangle; c=list(mr.exterior.coords)
            e1=_m.dist(c[0],c[1]); e2=_m.dist(c[1],c[2])
            print(u,t,a,'ratio',round(min(e1,e2)/max(e1,e2),2),'fill',round(g.area/mr.area,2))
