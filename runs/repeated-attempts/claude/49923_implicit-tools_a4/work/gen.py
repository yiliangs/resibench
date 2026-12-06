import json
from geo import *
from shapely.geometry import LineString, Point
OUTL=OUT
def ray(p,dirn):
    # extend from p in direction dirn until outline; back off 0.1
    import numpy as np
    u,v=p; du,dv=dirn
    L=LineString([(u,v),(u+du*5,v+dv*5)])
    inter=L.intersection(OUTL.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    best=min(pts,key=lambda q:Point(p).distance(q))
    return (best.x-du*0.1, best.y-dv*0.1)
S=lambda u: ray((u,1.0),(0,-1))   # to south facade
N=lambda u: ray((u,14.0),(0,1))   # to north facade
Wf=lambda v: ray((1.0,v),(-1,0))
Ef=lambda v: ray((34.5,v),(1,0))
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def Lb(p,t,unit=None): labels.append((p,t,unit))
def D(p,w,k='room'): doors.append((p,w,k))
# --- public corridor
vS=6.07; vSm=5.42; vN=9.19; vNm=8.35
y1=12.4; y2=23.0; x1=13.95; x2=21.6
W([(5.73,vS),(y1,vS),(y1,vSm),(y2,vSm),(y2,vS),(29.72,vS)],0.3)
W([(5.73,vN),(x1,vN),(x1,vNm),(x2,vNm),(x2,vN),(29.72,vN)],0.3)
W([(5.73,vS),(5.73,vN)],0.3); W([(29.72,vS),(29.72,vN)],0.3)
W([(10.87,7.64),(10.87,vN)],0.18); W([(24.55,7.635),(24.55,vN)],0.18)
Lb((17.5,7.0),'corridor')
# party walls
W([S(y1),(y1,vSm)],0.25); W([S(y2),(y2,vSm)],0.25)
W([(x1,vN),N(x1)],0.25); W([(x2,vN),N(x2)],0.25)
W([Wf(8.2),(5.73,8.2)],0.25); W([(29.72,8.2),Ef(8.2)],0.25)
U={'SW':0,'NW':1,'SE':3,'NE':2,'Smid':4,'Nmid':5}
# ---- SW
u=U['SW']
W([Wf(4.5),(2.9,4.5)],0); W([(2.9,4.5),(y1,4.5)],0.12)
W([(2.9,4.5),(2.9,8.2)],0.12); W([(2.9,vS),(5.73,vS)],0.12)
W([S(5.73),(5.73,4.5)],0.12); W([S(8.9),(8.9,4.5)],0.12)
Lb((2.5,2.5),'living',u); Lb((1.4,6.5),'kitchen',u); Lb((4.3,7.2),'bathroom',u)
Lb((7.3,2.5),'bedroom',u); Lb((10.6,2.5),'bedroom',u); Lb((8.0,5.3),'corridor',u)
D((11.6,vS),1.0,'entrance'); D((4.3,4.5),0.9); D((7.3,4.5),0.8); D((10.4,4.5),0.8); D((4.3,vS),0.8); D((2.9,5.3),0.8)
# ---- SE (mirror)
u=U['SE']
W([Ef(4.5),(32.67,4.5)],0); W([(32.67,4.5),(y2,4.5)],0.12)
W([(32.67,4.5),(32.67,8.2)],0.12); W([(32.67,vS),(29.72,vS)],0.12)
W([S(29.72),(29.72,4.5)],0.12); W([S(26.55),(26.55,4.5)],0.12)
Lb((33.0,2.5),'living',u); Lb((34.1,6.5),'kitchen',u); Lb((31.2,7.2),'bathroom',u)
Lb((28.1,2.5),'bedroom',u); Lb((24.8,2.5),'bedroom',u); Lb((27.5,5.3),'corridor',u)
D((23.9,vS),1.0,'entrance'); D((31.2,4.5),0.9); D((28.1,4.5),0.8); D((25.2,4.5),0.8); D((31.2,vS),0.8); D((32.67,5.3),0.8)
# ---- NW
u=U['NW']
W([(3.9,8.2),(3.9,11.6)],0.12); W([Wf(11.6),(5.73,11.6)],0.12)
W([(5.73,10.7),(5.73,11.6)],0.12); W([(5.73,11.6),N(5.73)],0)
W([(5.73,10.7),(x1,10.7)],0.12); W([(8.4,10.7),N(8.4)],0.12); W([(10.6,10.7),N(10.6)],0.12)
Lb((2.0,10.0),'bedroom',u); Lb((3.0,13.5),'living',u); Lb((7.0,13.0),'kitchen',u)
Lb((9.5,12.5),'bathroom',u); Lb((12.2,12.5),'bedroom',u); Lb((9.0,9.95),'corridor',u)
D((12.95,vN),1.0,'entrance'); D((3.9,10.0),0.8); D((4.8,11.6),0.9); D((7.0,10.7),0.8); D((9.5,10.7),0.8); D((12.2,10.7),0.8)
# ---- NE
u=U['NE']
W([(31.67,8.2),(31.67,11.6)],0.12); W([Ef(11.6),(29.72,11.6)],0.12)
W([(29.72,10.7),(29.72,11.6)],0.12); W([(29.72,11.6),N(29.72)],0)
W([(29.72,10.7),(x2,10.7)],0.12); W([(27.1,10.7),N(27.1)],0.12); W([(24.9,10.7),N(24.9)],0.12)
Lb((33.6,10.0),'bedroom',u); Lb((32.6,13.5),'living',u); Lb((28.4,13.0),'kitchen',u)
Lb((26.0,12.5),'bathroom',u); Lb((23.3,12.5),'bedroom',u); Lb((26.5,9.95),'corridor',u)
D((22.35,vN),1.0,'entrance'); D((31.67,10.0),0.8); D((30.7,11.6),0.9); D((28.4,10.7),0.8); D((26.0,10.7),0.8); D((23.3,10.7),0.8)
# ---- Smid
u=U['Smid']
W([(y1,3.5),(16.2,3.5)],0.12); W([S(16.2),(16.2,3.5)],0.12); W([(14.9,3.5),(14.9,vSm)],0.12)
W([(16.2,3.5),(17.2,3.5),(17.2,vSm)],0); W([(20.0,vSm),(20.0,3.5),(y2,3.5)],0)
Lb((14.2,1.8),'bedroom',u); Lb((13.6,4.5),'bathroom',u); Lb((16.0,4.5),'corridor',u)
Lb((19.5,1.8),'living',u); Lb((21.5,4.5),'kitchen',u)
D((16.05,vSm),1.0,'entrance'); D((15.5,3.5),0.8); D((14.9,4.45),0.8)
# ---- Nmid
u=U['Nmid']
W([(x1,11.2),(18.8,11.2)],0.12); W([(18.8,11.2),(x2,11.2)],0)
W([(16.2,vNm),(16.2,11.2)],0.12); W([(18.8,vNm),(18.8,11.2)],0.12); W([(17.3,11.2),N(17.3)],0.12)
Lb((15.0,9.8),'bathroom',u); Lb((17.5,9.8),'corridor',u); Lb((20.2,9.8),'kitchen',u)
Lb((15.5,13.5),'bedroom',u); Lb((19.5,13.5),'living',u)
D((17.5,vNm),1.0,'entrance'); D((16.2,9.8),0.8); D((16.75,11.2),0.8); D((18.05,11.2),0.9)

out={"facade":0.3,
 "walls":[{"path":[list(tg(p)) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict(at=list(tg(p)),type=t,**({"unit":un} if un is not None else {})) for p,t,un in labels],
 "doors":[{"at":list(tg(p)),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('layout.json','w'))
