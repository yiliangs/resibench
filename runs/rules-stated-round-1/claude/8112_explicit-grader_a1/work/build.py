import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
exec(open('geo.py').read().split("ang=")[0])
ang=math.degrees(math.atan2(3.43,2.57))
def tolocal(p):
    th=math.radians(-ang);c,s=math.cos(th),math.sin(th);x,y=p
    return (x*c-y*s,x*s+y*c)
def toraw(p):
    th=math.radians(ang);c,s=math.cos(th),math.sin(th);x,y=p
    return [round(x*c-y*s,2),round(x*s+y*c,2)]
F=0.3
W=[] # (path, t)
def w(path,t): W.append((path,t))
# ---- west half
w([(6.29,-0.4),(21.0,-0.4)],0.2)
w([(13.75,-7.14),(13.75,-0.4)],0.2)
w([(16.17,-7.14),(16.17,-0.4)],0.2)
w([(21.0,-0.4),(21.0,3.4)],0.2)
w([(24.2,-7.14),(24.2,4.89)],0.25)
# SW unit
w([(10.05,-7.6),(10.05,-0.4)],0.1)
w([(6.29,-4.0),(10.05,-4.0)],0.1)
w([(10.05,-5.0),(13.75,-5.0)],0.1)
w([(11.9,-5.0),(11.9,-2.3),(13.75,-2.3)],0.1)
# N unit
w([(10.5,-0.4),(10.5,1.25)],0.1)
w([(10.5,1.25),(10.5,4.85)],0.0)
w([(10.5,1.25),(16.3,1.25)],0.1)
w([(12.65,1.25),(12.65,3.5)],0.1)
w([(16.3,-0.4),(16.3,2.92)],0.1)
# W3 unit
w([(16.17,-2.1),(24.2,-2.1)],0.1)
w([(22.4,-2.1),(22.4,0.8)],0.1)
w([(21.0,0.8),(24.2,0.8)],0.1)
w([(20.5,-7.14),(20.5,-4.6)],0.1)
w([(20.5,-4.6),(20.5,-2.1)],0.0)
w([(20.5,-4.6),(24.2,-4.6)],0.1)
# ---- east half
w([(27.5,-0.35),(42.27,-0.35)],0.2)
w([(32.45,-7.14),(32.45,-0.35)],0.2)
w([(34.94,-7.14),(34.94,-0.35)],0.2)
w([(27.5,-0.35),(27.5,3.4)],0.2)
# E3
w([(24.2,-2.1),(32.45,-2.1)],0.1)
w([(26.0,-2.1),(26.0,0.8)],0.1)
w([(24.2,0.8),(27.5,0.8)],0.1)
w([(28.0,-7.14),(28.0,-4.3)],0.1)
w([(28.0,-4.3),(28.0,-2.1)],0.0)
w([(24.2,-4.3),(28.0,-4.3)],0.1)
# NE unit
w([(32.4,-0.35),(32.4,3.02)],0.1)
w([(32.4,1.25),(38.2,1.25)],0.1)
w([(35.95,1.25),(35.95,4.3)],0.1)
w([(38.2,-0.35),(38.2,1.25)],0.1)
w([(38.2,1.25),(38.2,4.98)],0.0)
# SE unit
w([(38.65,-8.0),(38.65,-0.35)],0.1)
w([(38.65,-4.0),(42.27,-4.0)],0.1)
w([(34.94,-5.0),(38.65,-5.0)],0.1)
w([(36.8,-5.0),(36.8,-2.3),(34.94,-2.3)],0.1)

L=[] # labels (pt,type,unit)
def lab(p,t,u=None): L.append((p,t,u))
# W corridor
lab((14.95,-1.1),'corridor'); lab((33.7,-1.1),'corridor')
# SW unit 1
U=1
lab((8,-2),'living',U); lab((8,-6),'bedroom',U); lab((12,-6),'kitchen',U); lab((12.8,-3.6),'bathroom',U); lab((12,-1.4),'corridor',U)
# N unit 0
U=0
lab((8.5,2),'living',U); lab((11.5,3),'kitchen',U); lab((13,0.5),'corridor',U); lab((14.5,2),'bathroom',U); lab((18.5,1.2),'bedroom',U)
# W3 unit 2
U=2
lab((18.3,-4.5),'living',U); lab((22.3,-3.3),'kitchen',U); lab((22.3,-5.8),'balcony',U); lab((19,-1.3),'corridor',U); lab((23.2,-0.6),'bathroom',U); lab((22.6,2.8),'bedroom',U)
# E3 unit 4
U=4
lab((30.2,-4.5),'living',U); lab((26.1,-3.3),'kitchen',U); lab((26.1,-5.8),'balcony',U); lab((29.5,-1.3),'corridor',U); lab((25.2,-0.6),'bathroom',U); lab((25.9,2.8),'bedroom',U)
# NE unit 3
U=3
lab((40.2,2),'living',U); lab((37.1,3),'kitchen',U); lab((35,0.5),'corridor',U); lab((34.2,2),'bathroom',U); lab((30,1.2),'bedroom',U)
# SE unit 5
U=5
lab((40.4,-2),'living',U); lab((40.4,-6),'bedroom',U); lab((36.8,-6),'kitchen',U); lab((35.9,-3.6),'bathroom',U); lab((37,-1.4),'corridor',U)

D=[] # (pt,width,kind)
def dr(p,wd=0.8,k='room'): D.append((p,wd,k))
# entrances
for p in [(13.75,-1.16),(16.17,-1.16),(14.95,-0.4),(32.45,-1.11),(34.94,-1.11),(33.7,-0.35)]: dr(p,1.0,'entrance')
# SW
dr((10.05,-1.6),0.85); dr((10.05,-4.5),0.8); dr((11.0,-5.0),0.8); dr((11.9,-3.6),0.8)
# N
dr((10.5,0.45),0.85); dr((13.3,1.25),0.8); dr((16.3,0.45),0.85)
# W3
dr((17.6,-2.1),0.9); dr((22.4,-1.3),0.8); dr((21.7,0.8),0.8); dr((20.5,-5.8),0.9)
# E3
dr((30.8,-2.1),0.9); dr((26.0,-1.3),0.8); dr((26.75,0.8),0.8); dr((28.0,-5.8),0.9)
# NE
dr((38.2,0.45),0.85); dr((35.3,1.25),0.8); dr((32.4,0.45),0.85)
# SE
dr((38.65,-1.6),0.85); dr((38.65,-4.5),0.8); dr((37.7,-5.0),0.8); dr((36.8,-3.6),0.8)

out={"facade":F,
 "walls":[{"path":[toraw(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict({"at":toraw(p),"type":t},**({} if u is None else {"unit":u})) for p,t,u in L],
 "doors":[{"at":toraw(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
# local sim
OL=Polygon([tolocal(p) for p in O])
inner=OL.buffer(-F,join_style=2)
solids=[OL.difference(inner)]+[Polygon([tolocal(p) for p in c]) for c in (C1,C2)]
for path,t in W:
    if t>0: solids.append(LineString(path).buffer(t/2,cap_style=2,join_style=2))
free=OL.difference(unary_union(solids))
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
area={}
used=set()
for p,t,u in L:
    hit=[i for i,g in enumerate(polys) if g.contains(Point(p))]
    if not hit: print('label miss',p,t,u); continue
    i=hit[0]; used.add(i)
    print(u,t,round(polys[i].area,2))
    if t!='balcony' and u is not None: area[u]=area.get(u,0)+polys[i].area
# zero walls merge: note simulated separately
for i,g in enumerate(polys):
    if i not in used and g.area>0.01: print('unlabeled',round(g.area,3),g.representative_point())
print({k:round(v,1) for k,v in sorted(area.items())})
