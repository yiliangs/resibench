from geo import *
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union, polygonize
F=0.3
inner=O.buffer(-F,join_style=2)
clipP=O.buffer(-0.12,join_style=2)
walls=[];labels=[];doors=[]
def W(path,t,clip=True):
    ls=LineString([toW(p) for p in path])
    if clip:
        g=ls.intersection(clipP)
        if g.geom_type!='LineString': raise Exception(g)
        ls=g
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in ls.coords],"thickness":t})
def ring(core,off):
    P=Polygon(core).buffer(off,join_style=2)
    cs=list(P.exterior.coords)
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in cs],"thickness":round(2*off,2)})
def L(p,typ,u=None):
    d={"at":list(toW(p)),"type":typ}
    if u is not None: d["unit"]=u
    labels.append(d)
def D(p,w=0.9,k="room"): doors.append({"at":list(toW(p)),"width":w,"kind":k})
B,T=-4,11
# staircase walls
W([(14.82,B),(14.82,T)],0.46)
W([(17.78,B),(17.78,T)],0.34)
# ---- east unit 1
W([(17.78,5.85),(25.6,5.85)],0.22,False)
W([(23.085,5.85),(23.085,T)],0.2)
W([(20.2,5.85),(20.2,T)],0.12)
W([(25.6,4.5),(25.6,T)],0.15)
W([(25.6,4.5),(29.0,4.5)],0.12,False)
W([(17.78,3.1),(29.0,3.1)],0.15,False)
W([(29.0,B),(29.0,T)],0.15)
W([(21.6,B),(21.6,3.1)],0.12)
W([(25.3,B),(25.3,3.1)],0.12)
W([(29.0,4.5),(32.6,4.5)],0)
W([(32.6,4.5),(32.6,T)],0)
LX,LY=32.9,3.6
W([(LX,B),(LX,LY)],0.3)
W([(LX,LY),(40,LY)],0.3)
c=[k['polygon'] for k in d['cores']]
ring(c[3],0.08)  # shaft at u32
ring(c[4],0.08)  # shaft at u10
u=1
L((19.0,4.4),'corridor',u); L((19.0,6.9),'storeroom',u); L((21.6,6.9),'bathroom',u); L((24.3,6.9),'bathroom',u)
L((19.7,1.0),'bedroom',u); L((23.4,1.0),'bedroom',u); L((27.1,1.0),'bedroom',u); L((27.3,6.2),'bedroom',u)
L((30.8,6.2),'kitchen',u); L((31,1.0),'living',u); L((36,1.0),'balcony',u)
D((17.78,4.5),1.0,'entrance')
D((19.0,5.85)); D((21.6,5.85)); D((24.3,5.85)); D((19.7,3.1)); D((23.4,3.1)); D((27.1,3.1)); D((27.3,4.5)); D((29.0,3.8))
D((LX,1.0),1.0)
# ---- west unit 0
W([(B-4,3.1),(14.82,3.1)],0.15)
W([(7.2,3.1),(7.2,T)],0.15)
W([(7.2,4.6),(14.82,4.6)],0.12,False)
W([(9.84,4.6),(9.84,T)],0.16)
W([(12.6,4.6),(12.6,T)],0.12)
W([(10.5,B),(10.5,3.1)],0.3)
u=0
L((5.3,5.2),'bedroom',u); L((8.5,6.0),'kitchen',u); L((11.2,6.0),'bathroom',u); L((13.6,6.0),'storeroom',u)
L((11,3.85),'corridor',u); L((7,1.0),'living',u); L((12.6,1.0),'balcony',u)
D((14.82,3.85),1.0,'entrance')
D((7.2,3.85)); D((8.5,4.6)); D((11.2,4.6)); D((13.6,4.6)); D((8.8,3.1)); D((10.5,1.0),1.0)
out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
# evaluate
from shapely.geometry import LineString as LS
wg=[LS(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in walls if w['thickness']>0]
cores=[Polygon(k['polygon']) for k in d['cores']]
free=inner.difference(unary_union(wg+cores))
lines=unary_union([LS(w['path']) for w in walls if w['thickness']==0]+[free.boundary])
polys=[p for p in polygonize(lines) if free.contains(p.representative_point())]
tot={}
for lb in labels:
    pt=Point(lb['at']); hit=[p for p in polys if p.contains(pt)]
    a=hit[0].area if hit else None
    print(lb['type'],lb.get('unit'),round(a,2) if a else 'NONE')
    if lb['type']!='balcony' and a: tot[lb.get('unit')]=tot.get(lb.get('unit'),0)+a
print(tot)
lab=[p for p in polys if any(p.contains(Point(l['at'])) for l in labels)]
print('unlabeled', sorted(round(p.area,2) for p in polys if p not in lab))
