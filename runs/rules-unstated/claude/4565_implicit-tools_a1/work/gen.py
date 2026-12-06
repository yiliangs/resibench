import json
from geo import tg, d
M=36.51  # mirror axis*2
DW=0.25; IW=0.12
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def L(at,typ,unit=None): labels.append((at,typ,unit))
def D(at,w,kind='room'): doors.append((at,w,kind))
def half(uA,uB,uC):
    # demising / corridor
    W([(0.15,5.45),(11.3,5.45)],DW)          # B north wall / corridor bottom
    W([(11.3,0.25),(11.3,5.45)],DW)          # B/C
    W([(11.3,4.6),(14.58,4.6)],DW)           # lobby / C living
    W([(14.58,4.6),(14.58,9.6)],DW)          # core east / C hall
    W([(7.3,9.6),(14.58,9.6)],DW)            # core top
    W([(7.3,7.0),(7.3,9.6)],DW)              # A hall / core
    W([(5.0,7.0),(7.3,7.0)],DW)              # corridor top west
    W([(5.0,5.45),(5.0,7.0)],DW)             # corridor west
    W([(10.7,9.6),(10.7,13.9)],DW)           # A/C north
    # A interior
    W([(5.0,7.0),(5.0,13.9)],IW)
    W([(7.3,9.6),(7.3,13.9)],IW)
    W([(5.0,11.3),(7.3,11.3)],IW)
    W([(0.15,8.2),(5.0,8.2)],IW)
    W([(0.15,9.8),(5.0,9.8)],0)
    # B interior
    W([(5.6,0.25),(5.6,5.45)],IW)
    W([(5.6,3.4),(11.3,3.4)],IW)
    W([(7.2,3.4),(7.2,5.45)],IW)
    W([(9.4,3.4),(9.4,5.45)],IW)
    W([(0.15,3.4),(2.9,3.4)],0)
    W([(2.9,3.4),(2.9,5.45)],0)
    # C interior
    W([(14.58,4.6),(16.1,4.6)],IW)
    W([(16.1,4.6),(18.25,4.6)],0)
    W([(16.1,4.6),(16.1,9.6)],IW)
    W([(16.1,7.2),(18.25,7.2)],IW)
    W([(16.1,9.6),(18.25,9.6)],IW)
    W([(14.0,9.6),(14.0,13.9)],IW)
    W([(14.0,11.0),(16.6,11.0)],IW)
    W([(16.6,9.6),(16.6,11.0)],IW)
    # labels
    L((2.5,7.0),'bedroom',uA); L((2.5,9.0),'kitchen',uA); L((2.5,11.8),'living',uA)
    L((6.1,8.5),'corridor',uA); L((6.1,12.5),'bathroom',uA); L((9.0,11.7),'bedroom',uA)
    L((2.5,1.8),'living',uB); L((1.5,4.4),'kitchen',uB); L((6.4,4.4),'corridor',uB)
    L((8.3,4.4),'bathroom',uB); L((8.4,1.8),'bedroom',uB); L((10.3,4.4),'storeroom',uB)
    L((14.7,2.3),'living',uC); L((17.1,5.9),'kitchen',uC); L((17.1,8.4),'bathroom',uC)
    L((15.4,7.0),'corridor',uC); L((12.3,11.7),'bedroom',uC); L((16.0,12.4),'bedroom',uC)
    L((9.0,6.5),'corridor',None)
    # doors
    D((6.15,7.0),1.0,'entrance'); D((6.4,5.45),1.0,'entrance'); D((14.58,5.4),1.0,'entrance')
    D((5.0,7.65),0.8); D((5.0,9.0),0.8); D((5.0,10.5),0.8); D((6.15,11.3),0.8); D((7.3,10.5),0.8)
    D((5.6,4.4),0.8); D((7.2,4.4),0.8); D((6.4,3.4),0.8); D((10.3,3.4),0.8)
    D((15.4,4.6),0.9); D((16.1,8.4),0.8); D((14.0,10.35),0.8); D((15.3,11.0),0.8)
n0=len(walls); nl=len(labels); nd=len(doors)
half(0,3,2)
mir=lambda p:(M-p[0],p[1])
# east half mirrored
ws=list(walls); ls=list(labels); ds=list(doors)
for p,t in ws: walls.append(([mir(q) for q in p],t))
for a,ty,u in ls:
    labels.append((mir(a),ty,{0:1,3:5,2:4}.get(u) if u is not None else None))
for a,w,k in ds: doors.append((mir(a),w,k))
W([(18.255,0.25),(18.255,13.9)],DW)
out={"facade":0.3,
 "walls":[{"path":[list(tg(q)) for q in p],"thickness":t} for p,t in walls],
 "labels":[dict(at=list(tg(a)),type=ty,**({"unit":u} if u is not None else {})) for a,ty,u in labels],
 "doors":[{"at":list(tg(a)),"width":w,"kind":k} for a,w,k in doors]}
json.dump(out,open('layout.json','w'))
