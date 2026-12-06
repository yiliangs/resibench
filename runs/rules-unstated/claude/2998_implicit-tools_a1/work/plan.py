# ---------- unit 0, frame A ----------
A='A'
xL,xB,xH,y1,y2=9.9,13.9,16.2,3.0,4.32
Wx(A,y1,xL,17.0,0.1,e=True)
Wx(A,y2,xL,xH,0.1)
Wy(A,xL,0,6,0.12,s=True,e=True)
Wy(A,xB,0,y1,0.12,s=True)
Wy(A,xH,y2,6,0.1,e=True)
Wy(A,12.1,y2,6,0.1,e=True)
Wy(A,13.5,y2,6,0.1,e=True)
Wx(A,y2,7.0,xL,0)
Wy(A,7.0,y2,6,0,e=True)
LX,LY=7.4,2.0
Wy(A,LX,0,LY,0.3,s=True)
Wx(A,LY,LX,5,0.3,e=True)
lab(A,(5.5,3.5),'living',0); lab(A,(8.4,6.0),'kitchen',0); lab(A,(5.0,0.5),'balcony',0)
lab(A,(11.9,1.0),'bedroom',0); lab(A,(16.0,1.0),'bedroom',0); lab(A,(12.0,3.66),'corridor',0)
lab(A,(11.0,6.0),'bathroom',0); lab(A,(12.8,6.0),'storeroom',0); lab(A,(14.9,6.6),'bathroom',0)
door(A,(xL,(y1+y2)/2),0.9); door(A,(13.3,y1)); door(A,(14.6,y1))
door(A,(11.0,y2)); door(A,(12.8,y2),0.7); door(A,(14.9,y2)); door(A,(LX,0.6),1.0)
# entrance on stair ring
def ringx(fr,y,x0,x1):
    l=LineString([G((x0,y),fr),G((x1,y),fr)]); p=l.intersection(clus.exterior)
    pts=[c for g in getattr(p,'geoms',[p]) for c in g.coords]
    q=min(pts,key=lambda c:math.hypot(c[0]-G((x0,y),fr)[0],c[1]-G((x0,y),fr)[1])); return L(q,fr)
door(A,(xH,(y1+y2)/2),1.0,'entrance')
Wy(A,xH,y1,y2,0.1)
lab(A,(17.2,5.0),'corridor')
# ---------- unit 1, frame B ----------
B='B'
y1,y2=-0.35,0.95
xH2,xS=24.3,27.3
Wx(B,y1,23.5,32.9,0.1,s=True)
Wy(B,25.7,-2,y1,0.12,s=True); Wy(B,29.3,-2,y1,0.12,s=True)
Wy(B,32.9,-2,y2,0.12,s=True)
Wx(B,y2,xS,32.9,0.1)
# store + shower north of thin shaft
sh=[L(p,B) for p in CORES[7]['polygon']]
W(B,[(24.44,2.24),(xH2,2.24),(xH2,3.5)],0.1,e=True)
W(B,[(27.1,2.04),(xS,2.04),(xS,y2)],0.1)
Wy(B,xS,2.04,3.5,0.1,e=True)
Wy(B,29.6,y2,3.5,0.1,e=True)
Wy(B,31.4,y2,3.5,0.1,e=True)
Wx(B,y2,32.9,34.4,0)
Wy(B,34.4,y2,3.5,0,e=True)
LX2,LY2=35.4,-0.6
Wy(B,LX2,-3,LY2,0.3,s=True)
Wx(B,LY2,LX2,37,0.3,e=True)
lab(B,(36.0,1.0),'living',1); lab(B,(32.4,2.5),'kitchen',1); lab(B,(37.3,-2.8),'balcony',1)
lab(B,(23.8,-2.5),'bedroom',1); lab(B,(27.5,-2.5),'bedroom',1); lab(B,(31.1,-2.5),'bedroom',1)
lab(B,(25.0,0.5),'corridor',1); lab(B,(25.8,3.2),'storeroom',1); lab(B,(28.45,2.5),'bathroom',1); lab(B,(30.5,2.5),'bathroom',1)
door(B,(32.9,(y1+y2)/2),0.9); door(B,(25.1,y1)); door(B,(28.6,y1)); door(B,(30.0,y1))
door(B,(xH2,3.1),0.7); door(B,(28.45,y2)); door(B,(30.5,y2)); door(B,(LX2,-3.0),1.0)
q=ringx(B,0.3,26,19); door(B,q,1.0,'entrance')
