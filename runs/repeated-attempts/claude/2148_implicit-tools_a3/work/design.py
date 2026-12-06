import json, sys
from shapely.geometry import Polygon
from geo import *
P=dict(KN2=7.9, KS1=-1.75, CWn=21.5, CWs=21.45, Y1=9.715, SPLw=2.82, BW=0.6, NN=13.4, SS=-7.46, Y2=-3.725, SPLe=3.2, BALC_N1=0, BALC_S2=0, KN=12.5, KS=-6.56, D=0.25, I=0.1)
for a in sys.argv[1:]:
    k,v=a.split('='); P[k]=float(v)
SPL=2.82; SPLe=P['SPLe']
WF=16.72; EF=30.27; NF=19.64; SF=-13.7
D=P['D']; I=P['I']
walls=[]; labels=[]; doors=[]
def W(path,t=I): walls.append({"path":[list(p) for p in path],"thickness":t})
def Lb(at,typ,unit=None):
    l={"at":list(at),"type":typ}
    if unit is not None: l["unit"]=unit
    labels.append(l)
def Dr(at,w=0.9,kind="room"): doors.append({"at":list(at),"width":w,"kind":kind})
cores=[Polygon([toL(p) for p in k['polygon']]) for k in d['cores']]
from shapely.geometry import Polygon as _P
def ring(i):
    c=_P(d['cores'][i]['polygon']).buffer(0.06, join_style=2)
    wp=[[round(x,2),round(y,2)] for x,y in c.exterior.coords]
    walls.append({"path":[list(toL(p)) for p in wp],"thickness":0.1,"world":wp})
# ================= NORTH core corridor
CWn=P['CWn']; NS=9.70; NN=P['NN']; CEn=27.0
W([(EF,12.12),(CEn,12.12),(CEn,NN),(CWn,NN),(CWn,NS),(25.04,NS),(25.04,9.13),(EF,9.13)],D)
W([(WF,P['Y1']),(CWn,P['Y1'])],D)
if P['Y1']>NS+0.01: W([(20.6,NS),(CWn,NS)])
Lb((22.3,10.3),"corridor")
# ================= SOUTH core corridor
CWs=P['CWs']; SN=-3.71; SS=P['SS']; CEs=26.95
W([(EF,-6.21),(CEs,-6.21),(CEs,SS),(CWs,SS),(CWs,SN),(25.02,SN),(25.02,-3.19),(EF,-3.19)],D)
W([(WF,P['Y2']),(CWs,P['Y2'])],D)
if P['Y2']<SN-0.01: W([(20.6,SN),(CWs,SN)])
Lb((22.2,-4.3),"corridor")
# ================= N2/S1 split
JU=25.35
W([(WF,P['SPLw']),(20.0,P['SPLw']),(20.0,SPL),(JU,SPL),(JU,SPLe),(31.5,SPLe)],D)
# ================= N1 (unit 1)
u=1
W([(CWn,NN),(CWn,NF)])                      # west zone | middle
W([(WF,P['KN']),(CWn,P['KN'])],0)           # kitchen | living
if P['BALC_N1']: W([(16.74,13.72),(16.74,16.83)],0.3); Lb((15.6,15.2),"balcony",u); Dr((16.74,15.3))
HB=NN+1.75; BN=NN+3.2; HC=25.2; BX=25.6
W([(CWn,HB),(HC,HB)])                       # bath | hall strip
W([(HC,NN),(HC,HB)])
W([(CWn,BN),(EF,BN)])                       # bedrooms south wall
W([(BX,BN),(BX,NF)])
W([(CEn,NN),(CEn,BN)])                      # column | BR3
Lb((19,11),"kitchen",u); Lb((19,17.5),"living",u)
Lb((23.3,14.2),"bathroom",u); Lb((26.1,15.0),"corridor",u)
Lb((28.6,14.3),"bedroom",u); Lb((23.5,18),"bedroom",u); Lb((27.8,18),"bedroom",u)
Dr((26.1,NN),1.0,"entrance"); Dr((CWn,15.9)); Dr((23.3,HB),0.8); Dr((23.5,BN)); Dr((26.4,BN)); Dr((CEn,14.6))
# ================= N2 (unit 0)
u=0
LB=20.6; KZ=20.0; BT=8.0; ST=4.2; BB=5.3; RB=5.9
W([(16.72,4.77),(16.72,7.9)],0.3); Lb((15.6,6.3),"balcony",u); Dr((16.72,6.3))
W([(LB,BB),(LB,NS)])                        # living | bath, hall strip
W([(22.95,BB),(LB,BB)])                     # kitchen | bath (ends at shaft ring)
W([(WF,P['KN2']),(LB,P['KN2'])],0)
W([(LB,BT),(23.37,BT)])                     # bath | hall strip
W([(23.37,SPL),(23.37,BT)])                 # bath | column
W([(23.37,ST),(JU,ST)])                     # store
W([(JU,SPLe),(JU,9.13)])                   # hall | bedrooms
W([(JU,RB),(EF,RB)])
Lb((18.5,6),"living",u); Lb((18.5,9.2),"kitchen",u)
Lb((21.8,6.5),"bathroom",u); Lb((24.3,7),"corridor",u); Lb((24.3,3.4),"storeroom",u)
Lb((27.7,7.5),"bedroom",u); Lb((27.7,4.5),"bedroom",u)
Dr((22.3,NS),1.0,"entrance"); Dr((LB,8.85)); Dr((21.8,BT),0.8); Dr((24.3,ST),0.8)
Dr((JU,8.4)); Dr((JU,5.0))
# ================= S1 (unit 3)
u=3
HS=-2.0; BW=P['BW']; SK=0.0
W([(16.72,-1.84),(16.72,1.28)],0.3); Lb((15.6,-0.3),"balcony",u); Dr((16.72,-0.3))
W([(LB,SN),(LB,BW)])
SKs=-0.9
W([(WF,P['KS1']),(LB,P['KS1'])],0)
W([(LB,SKs),(22.9,SKs)])                    # hall | store
W([(LB,BW),(JU,BW)])                        # store,living | bath
W([(22.9,SKs),(22.9,BW)])                    # column | store
W([(22.4,BW),(22.4,SPL)])                   # living alcove | bath
W([(JU,-3.19),(JU,SPL)])                   # hall | bedrooms
W([(JU,-0.8),(26.6,-0.8),(26.6,-0.2),(EF,-0.2)])
W([(25.24,BW),(25.24,1.8)],0.2)
W([(25.13,1.8),(25.13,SPL)],0.42)
Lb((18.5,1),"living",u); Lb((18.5,-3.0),"kitchen",u)
Lb((21.7,-0.35),"storeroom",u); Lb((24.0,-1.0),"corridor",u); Lb((23.6,1.4),"bathroom",u)
Lb((27.7,1.0),"bedroom",u); Lb((27.7,-2.0),"bedroom",u)
Dr((22.2,SN),1.0,"entrance"); Dr((LB,-2.85)); Dr((21.75,SKs),0.8); Dr((24.0,BW),0.8)
Dr((JU,-0.3),0.8); Dr((JU,-2.4))
# ================= S2 (unit 2)
u=2
HBs=SS-1.75; BNs=SS-3.2; HCs=25.2; BXs=25.6
W([(CWs,SS),(CWs,SF)])
W([(WF,P['KS']),(CWs,P['KS'])],0)
if P['BALC_S2']: W([(16.66,-10.8),(16.66,-7.68)],0.3); Lb((15.6,-9.2),"balcony",u); Dr((16.66,-9.3))
W([(CWs,HBs),(HCs,HBs)])
W([(HCs,SS),(HCs,HBs)])
W([(CWs,BNs),(EF,BNs)])
W([(BXs,BNs),(BXs,SF)])
W([(CEs,SS),(CEs,BNs)])
Lb((19,-5),"kitchen",u); Lb((19,-11.5),"living",u)
Lb((23.3,-8.3),"bathroom",u); Lb((26.1,-9.0),"corridor",u)
Lb((28.6,-8.4),"bedroom",u); Lb((23.5,-12),"bedroom",u); Lb((27.8,-12),"bedroom",u)
Dr((26.1,SS),1.0,"entrance"); Dr((CWs,-9.95)); Dr((23.3,HBs),0.8); Dr((23.5,BNs)); Dr((26.4,BNs)); Dr((CEs,-8.6))
# shaft rings (not for shafts in public corridors)
for i,k in enumerate(d['cores']):
    if k['type']=='shaft':
        c=cores[i].centroid
        pub = (CWn<c.x<CEn and NS<c.y<NN) or (CWs<c.x<CEs and SS<c.y<SN)
        if not pub: ring(i)
L={"facade":0.3,"walls":[{k:v for k,v in w.items() if k!='world'} for w in walls],"labels":labels,"doors":doors}
json.dump(L,open('local.json','w'))
def tw(p): return list(toW(p))
LW={"facade":0.3,
    "walls":[{"path":(w['world'] if 'world' in w else [tw(p) for p in w['path']]),"thickness":w['thickness']} for w in walls],
    "labels":[dict(l,at=tw(l['at'])) for l in labels],
    "doors":[dict(x,at=tw(x['at'])) for x in doors]}
json.dump(LW,open('layout.json','w'))
