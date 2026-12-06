from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import numpy as np, json, sys

FAC = 0.3
SC = float(sys.argv[1]) if len(sys.argv)>1 else 9.3
HW = 0.7
WE = SC-HW; EE = SC+HW
EE0 = 12.8
EE3 = 11.0
TH = 0.12
C12 = 18.0; C25 = 30.6
T3 = 9.6; T34 = 13.95; T40 = 26.3   # east unit boundaries
walls=[]; seeds=[]; doors=[]
def W(pts,th): walls.append(([list(map(float,p)) for p in pts],th))
def WL(s0,t0,s1,t1,th): W([L(s0,t0),L(s1,t1)],th)
def SL(s,t,typ,u): seeds.append((list(map(float,L(s,t))),typ,u))
def DL(s,t,w,k): doors.append((list(map(float,L(s,t))),w,k))

for c in CORES:
    W(list(c.buffer(0.10,join_style=2).exterior.coords),0.20)

# corridor: west edge straight; east edge with landings
WL(WE,0.0,WE,41.8,0.20)
WL(EE3,0.0,EE3,T3,0.20); WL(EE,T3,EE3,T3,0.20); WL(EE,T34,EE,T40,0.20)
WL(EE0,T40,EE0,41.8,0.20)
WL(EE3,T3,14.34,T3,0.20); WL(EE,T34,14.34,T34,0.20)      # landing2 edges
WL(EE,T40,13.34,T40,0.20)                               # landing1 north edge
WL(EE0,T40,EE,T40,0.20)                                 # step
WL(14.34,T34,21.6,T34,0.20)                             # u3/u4
WL(13.34,T40,21.0,T40,0.20)                             # u4/u0
WL(0.0,C12,WE,C12,0.20); WL(0.0,C25,WE,C25,0.20)

SF=4.8; SH=6.2
def unit_W(c0,c1,vestib,fsplits,ftypes,ssplits,stypes,u):
    WL(SF,c0,SF,c1,TH)
    v0,v1=vestib
    WL(SH,c0,SH,v0,TH); WL(SH,v1,SH,c1,TH)
    for t in fsplits: WL(-0.5,t,SF,t,TH)
    for t in ssplits: WL(SH,t,WE,t,TH)
    fb=[c0]+fsplits+[c1]
    for i,typ in enumerate(ftypes): SL(SF/2,(fb[i]+fb[i+1])/2,typ,u)
    sb=[c0]+ssplits+[c1]
    for i,typ in enumerate(stypes):
        m=(sb[i]+sb[i+1])/2
        if v0<m<v1: continue
        SL((SH+WE)/2,m,typ,u)
    SL((SF+SH)/2,(c0+c1)/2,"corridor",u)
    DL(WE,(v0+v1)/2,1.0,"entrance")
    for i in range(len(ftypes)): DL(SF,(fb[i]+fb[i+1])/2,0.85,"room")
    for i,typ in enumerate(stypes):
        m=(sb[i]+sb[i+1])/2
        if v0<m<v1: continue
        DL(SH,m,0.8,"room")

unit_W(0.0,C12,(6.8,8.6),[6.8,9.7,12.6,15.5],
       ["living","bedroom","bedroom","bedroom","bedroom"],
       [4.6,6.8,8.6,11.0,13.4],["kitchen","bathroom","V","bathroom","storeroom","storeroom"],1)
unit_W(C12,C25,(24.3,26.1),[21.0,26.8],["bedroom","living","bedroom"],
       [21.5,24.3,26.1],["bathroom","kitchen","V","storeroom"],2)
unit_W(C25,41.8,(35.2,37.0),[36.0],["living","bedroom"],
       [32.6,35.2,37.0],["bathroom","kitchen","V","storeroom"],5)

def unit_E(a0,a1,fac0,fac1,hall0,vestib,fsplits,ftypes,ssplits,stypes,u,ee,fac_a0=None):
    fa0=a0 if fac_a0 is None else fac_a0
    WL(fac1,fa0,fac1,a1,TH)
    v0,v1=vestib
    WL(hall0,a0,hall0,v0,TH); WL(hall0,v1,hall0,a1,TH)
    for t in fsplits: WL(fac1,t,fac0+1.0,t,TH)
    for t in ssplits: WL(ee,t,hall0,t,TH)
    fb=[fa0]+fsplits+[a1]
    for i,typ in enumerate(ftypes): SL((fac1+fac0)/2,(fb[i]+fb[i+1])/2,typ,u)
    sb=[a0]+ssplits+[a1]
    for i,typ in enumerate(stypes):
        m=(sb[i]+sb[i+1])/2
        if v0<m<v1: continue
        SL((ee+hall0)/2,m,typ,u)
    SL((hall0+fac1)/2,(a0+a1)/2,"corridor",u)
    DL(ee,(v0+v1)/2,1.0,"entrance")
    for i in range(len(ftypes)): DL(fac1,(fb[i]+fb[i+1])/2,0.85,"room")
    for i,typ in enumerate(stypes):
        m=(sb[i]+sb[i+1])/2
        if v0<m<v1: continue
        DL(hall0,m,0.8,"room")

# u3 south
unit_E(0.9,9.57,23.76,16.6,15.2,(4.6,5.6),[6.0,7.8],["living","bedroom","bedroom"],
       [4.6,5.6,6.8,8.2],["kitchen","V","bathroom","storeroom","storeroom"],3,EE3,fac_a0=3.0)
WL(15.88,9.57,21.4,9.57,TH)
SL(18.5,10.3,"storeroom",3)
DL(19.5,9.57,0.8,"room")
# u4 middle
unit_E(T34,T40,21.5,13.9,12.6,(16.6,18.4),[18.0,21.0,23.5],["living","bedroom","bedroom","bedroom"],
       [16.6,18.4,20.66,23.5],["kitchen","V","bathroom","bathroom","storeroom"],4,EE)
# u0 north (manual, skewed cap)
WL(16.8,29.6,16.8,41.8,TH)
WL(15.4,29.6,15.4,34.0,TH); WL(15.4,36.5,15.4,41.8,TH)
WL(16.8,35.0,23.4,35.0,TH)
for t in [34.0,36.5,38.5]: WL(EE0,t,15.4,t,TH)
SL(19.6,33.2,"living",0); SL(19.6,38.4,"bedroom",0)
SL(14.2,32.6,"kitchen",0); SL(14.2,37.5,"bathroom",0); SL(14.2,39.3,"storeroom",0)
SL(16.1,37.5,"corridor",0)
DL(EE0,35.25,1.0,"entrance")
DL(16.8,33.2,0.85,"room"); DL(16.8,38.4,0.85,"room")
DL(15.4,32.6,0.8,"room"); DL(15.4,37.5,0.8,"room"); DL(15.4,39.3,0.8,"room")

for pt in [L(SC,5.0),L(SC,20.0),L(SC,35.0),L(12.0,10.6),L(11.5,26.9),L(11.0,35.0)]:
    seeds.append((list(map(float,pt)),"corridor",None))

clipped=[]
for p,th in walls:
    inter = LineString(p).intersection(OUTLINE)
    if inter.is_empty: continue
    parts = list(inter.geoms) if inter.geom_type=="MultiLineString" else [inter]
    for g in parts:
        if g.geom_type=="LineString" and g.length>0.01:
            clipped.append((list(g.coords),th))
walls=clipped

out={"facade":FAC,
 "walls":[{"path":[[round(x,2),round(y,2)] for x,y in p],"thickness":th} for p,th in walls],
 "labels":[{"at":[round(pt[0],2),round(pt[1],2)],"type":t,**({"unit":u} if u is not None else {})} for pt,t,u in seeds],
 "doors":[{"at":[round(pt[0],2),round(pt[1],2)],"width":w,"kind":k} for pt,w,k in doors]}
json.dump(out,open("layout.json","w"),indent=1)
print("SC",SC,"walls",len(walls),"labels",len(seeds),"doors",len(doors))
