import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(-8.5,12.26)
def to_l(p):
    c,s=math.cos(-ang),math.sin(-ang); x,y=p; return (x*c-y*s, x*s+y*c)
def to_g(p):
    c,s=math.cos(ang),math.sin(ang); x,y=p; return (round(x*c-y*s,2), round(x*s+y*c,2))
FAC=0.3
OUT_G=Polygon(d['outline'])
OUT_L=Polygon([to_l(p) for p in d['outline']])
MID=OUT_L.buffer(-FAC/2, join_style=2)
walls=[]  # (pts_local, thickness, clip)
def W(pts,t,clip=False): walls.append((pts,t,clip))
labels=[]; doors=[]
def L(x,y,typ,u=None): labels.append(((x,y),typ,u))
def D(x,y,w,kind='room'): doors.append(((x,y),w,kind))
FX0,FX1=-7,13   # beyond facade, clipped
T_D=0.25; T_I=0.12
# ---------------- structure
YS=12.83; YN=36.75; YM=24.77
XC=5.65   # corridor east wall
YS2=13.8; YN2=35.9
W([[FX0,12.4],[1.03,12.4],[1.03,YS],[XC,YS]],T_D,True)
W([[XC,YS2],[FX1,YS2]],T_D,True)          # S unit east part north
W([[XC,YS],[XC,YN]],T_D)                  # corridor east wall
W([[FX0,37.2],[1.12,37.2],[1.12,YN],[XC,YN]],T_D,True)
W([[XC,YN2],[FX1,YN2]],T_D,True)
W([[1.03,12.4],[1.03,19.44],[4.06,19.44],[4.06,30.11],[1.12,30.11],[1.12,37.2]],T_D)  # around cores / corridor west
W([[FX0,YM],[4.06,YM]],T_D,True)          # W demising
W([[XC,YM],[FX1,YM]],T_D,True)            # E demising
# ---------------- U0 south
yh=10.8
W([[FX0,yh],[2.7,yh]],T_I,True)
W([[-2.0,yh],[-2.0,12.4]],T_I)
W([[-0.9,yh],[-0.9,-1]],T_I,True)
W([[2.7,yh],[2.7,-1]],T_I,True)
W([[2.7,yh],[5.3,yh]],0); W([[5.3,yh],[FX1,yh]],0,True); W([[5.3,yh],[5.3,YS]],0)
L(-3.2,9.2,'bedroom',0); L(0.9,9.2,'bedroom',0); L(-3.5,11.6,'bathroom',0)
L(1.0,11.6,'corridor',0); L(6.5,9.2,'living',0); L(7.5,12.5,'kitchen',0)
D(4.6,YS,1.0,'entrance'); D(-1.45,yh,0.8); D(0.9,yh,0.8); D(-2.0,11.6,0.8)
# ---------------- U1 north
yh=38.8
W([[FX0,yh],[2.7,yh]],T_I,True)
W([[-2.0,yh],[-2.0,37.2]],T_I)
W([[-0.9,yh],[-0.9,50]],T_I,True)
W([[2.7,yh],[2.7,50]],T_I,True)
W([[2.7,yh],[5.3,yh]],0); W([[5.3,yh],[FX1,yh]],0,True); W([[5.3,yh],[5.3,YN]],0)
L(-3.2,40.5,'bedroom',1); L(0.9,40.5,'bedroom',1); L(-3.5,38.0,'bathroom',1)
L(1.0,38.0,'corridor',1); L(6.5,40.5,'living',1); L(7.5,37.4,'kitchen',1)
D(4.6,YN,1.0,'entrance'); D(-1.45,yh,0.8); D(0.9,yh,0.8); D(-2.0,38.0,0.8)
# ---------------- U4 east-south (2.5)
W([[XC,18.8],[7.4,18.8]],0); W([[7.4,18.8],[FX1,18.8]],T_I,True)
W([[7.4,18.8],[7.4,21.2]],T_I); W([[XC,21.2],[FX1,21.2]],T_I,True)
W([[XC,15.6],[FX1,15.6]],0,True)
L(8.0,16.8,'living',4); L(7.5,14.7,'kitchen',4); L(6.5,20.0,'corridor',4); L(8.8,20.0,'bathroom',4); L(7.8,23.0,'bedroom',4)
D(XC,20.0,1.0,'entrance'); D(7.4,20.0,0.8); D(6.5,21.2,0.8)
# ---------------- U5 east-north (2.5)
W([[XC,30.8],[7.4,30.8]],0); W([[7.4,30.8],[FX1,30.8]],T_I,True)
W([[7.4,28.4],[7.4,30.8]],T_I); W([[XC,28.4],[FX1,28.4]],T_I,True)
W([[XC,34.0],[FX1,34.0]],0,True)
L(8.0,32.4,'living',5); L(7.5,34.9,'kitchen',5); L(6.5,29.6,'corridor',5); L(8.8,29.6,'bathroom',5); L(7.8,26.6,'bedroom',5)
D(XC,29.6,1.0,'entrance'); D(7.4,29.6,0.8); D(6.5,28.4,0.8)
# ---------------- U2 west-south
W([[FX0,16.1],[-0.5,16.1]],T_I,True)
W([[-0.5,12.4],[-0.5,19.9]],T_I)
W([[FX0,19.9],[-0.5,19.9]],T_I,True)
W([[-0.5,14.6],[1.03,14.6]],T_I)
W([[-0.5,21.0],[4.06,21.0]],T_I)
W([[2.0,21.0],[2.0,23.3],[4.06,23.3]],T_I)
W([[-0.5,19.9],[-0.5,21.0]],0)
W([[0.5,23.3],[2.0,23.3]],0); W([[0.5,23.3],[0.5,YM]],0)
L(-2.5,14.4,'bedroom',2); L(-2.5,18.0,'bedroom',2); L(0.25,13.7,'storeroom',2)
L(2.5,20.2,'corridor',2); L(3.0,22.1,'bathroom',2)
L(-2.0,22.5,'living',2); L(2.3,24.0,'kitchen',2)
D(4.06,20.25,1.0,'entrance'); D(-0.5,15.3,0.8); D(-0.5,18.0,0.8); D(0.25,14.6,0.7)
D(3.0,21.0,0.8); D(0.5,21.0,0.9)
# ---------------- U3 west-north
W([[FX0,33.2],[-0.5,33.2]],T_I,True)
W([[-0.5,37.2],[-0.5,29.6]],T_I)
W([[FX0,29.6],[-0.5,29.6]],T_I,True)
W([[-0.5,34.4],[1.12,34.4]],T_I)
W([[-0.5,28.5],[4.06,28.5]],T_I)
W([[2.0,28.5],[2.0,26.2],[4.06,26.2]],T_I)
W([[-0.5,29.6],[-0.5,28.5]],0)
W([[0.5,26.2],[2.0,26.2]],0); W([[0.5,26.2],[0.5,YM]],0)
L(-2.5,35.0,'bedroom',3); L(-2.5,31.4,'bedroom',3); L(0.3,35.6,'storeroom',3)
L(2.5,29.3,'corridor',3); L(3.0,27.3,'bathroom',3)
L(-2.0,27.0,'living',3); L(2.3,25.5,'kitchen',3)
D(4.06,29.3,1.0,'entrance'); D(-0.5,33.7,0.8); D(-0.5,31.4,0.8); D(0.3,34.4,0.7)
D(3.0,28.5,0.8); D(0.5,28.5,0.9)
# ---------------- public corridor
L(4.8,24.0,'corridor')
# ---------------- build
outw=[]
for pts,t,clip in walls:
    ls=LineString(pts)
    if clip:
        g=ls.intersection(MID)
        if g.geom_type!='LineString':
            g=max(g.geoms,key=lambda q:q.length)
        cs=list(g.coords)
    else: cs=pts
    outw.append({"path":[list(to_g(p)) for p in cs],"thickness":t})
res={"facade":FAC,"walls":outw,
 "labels":[dict({"at":list(to_g(p)),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in labels],
 "doors":[{"at":list(to_g(p)),"width":w,"kind":k} for p,w,k in doors]}
json.dump(res,open('layout.json','w'))
