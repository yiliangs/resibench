import json, sys
from geo import *
from shapely.ops import polygonize
P={'FAC':0.4,'XS':13.5,'V1':13.8,'XN':12.2,'D':0.3,'T':0.12,'R':0.3}
for a in sys.argv[1:]:
    k,v=a.split('='); P[k]=float(v)
FAC,XS,V1,XN,Dm,T,R=[P[k] for k in ['FAC','XS','V1','XN','D','T','R']]
walls=[];labels=[];doors=[]
def W(path,t): walls.append({'path':[list(p) for p in path],'thickness':t})
def L(at,typ,unit=None):
    d={'at':list(at),'type':typ}
    if unit is not None: d['unit']=unit
    labels.append(d)
def Dr(at,w,kind='room'): doors.append({'at':list(at),'width':w,'kind':kind})
# core ring
ring=[(18.85,14.27),(16.02,14.27),(16.02,16.23),(14.39,16.23),(14.39,17.45),(13.99,17.45),(13.99,18.58),(11.66,18.58),(11.66,17.45),(11.22,17.45),(11.22,5.83),(11.65,5.83),(11.65,4.63),(13.97,4.63),(13.97,5.83),(14.37,5.83),(14.37,6.98),(16.01,6.98),(16.01,8.95),(18.85,8.95)]
W(ring,R)
# demising
W([(XS,-1.43),(XS,4.61)],Dm)
W([(5.27,V1),(11.20,V1)],Dm)
W([(XN,24.48),(XN,18.60)],Dm)
# ---- SE unit 2
u=2
W([(16.03,-0.37),(16.03,4.61)],T)
W([(13.99,4.61),(16.03,4.61)],T)
W([(16.03,4.61),(16.03,6.96)],T)
W([(16.03,2.4),(17.6,2.4)],T)
W([(17.6,2.4),(17.6,8.93)],T)
W([(17.6,3.9),(21.45,3.9)],0)
W([(17.6,7.3),(20.31,7.3)],T)
L((15.0,1.5),'bedroom',u); L((19.3,1.5),'living',u); L((18.8,5.5),'kitchen',u)
L((16.9,6.5),'corridor',u); L((15.2,5.6),'bathroom',u); L((18.8,8.1),'storeroom',u)
Dr((16.8,8.95),1.0,'entrance'); Dr((16.03,3.4),0.8); Dr((17.6,3.05),0.8); Dr((16.03,5.7),0.8)
Dr((17.6,8.1),0.7); Dr((17.6,5.5),0.8)
# ---- SW unit 1
u=1
CB=9.55
W([(CB,-0.35),(CB,V1)],T)
W([(CB,3.0),(XS,3.0)],T)
W([(11.0,3.0),(11.0,4.61),(11.63,4.61)],T)
W([(5.0,4.4),(CB,4.4)],0)
W([(5.27,6.6),(CB,6.6)],T)
W([(5.27,(6.6+V1)/2),(CB,(6.6+V1)/2)],T)
BT=V1-3.0
W([(CB,BT),(11.2,BT)],T)
L((6.5,1.8),'living',u); L((7.4,5.5),'kitchen',u); L((7.4,8.4),'bedroom',u); L((7.4,V1-1.0),'bedroom',u)
L((11.4,0.8),'bedroom',u); L((12.2,3.7),'bathroom',u); L((10.2,6.5),'corridor',u); L((10.2,(BT+V1)/2),'bathroom',u)
Dr((11.22,7.2),1.0,'entrance'); Dr((CB,3.65),0.9); Dr((CB,5.5),0.9); Dr((10.27,3.0),0.8); Dr((11.0,3.8),0.8)
Dr((CB,8.4),0.8); Dr((CB,(6.6+V1)/2+0.5),0.8); Dr((10.35,BT),0.8)
# ---- NW unit 0
u=0
BR=V1+3.0
W([(CB,V1),(CB,20.4)],T)
W([(5.27,BR),(CB,BR)],T)
W([(CB,18.6),(11.64,18.6)],T)
W([(CB,20.4),(XN,20.4)],T)
W([(CB,20.4),(CB,23.7)],0)
L((7.4,(V1+BR)/2),'bedroom',u); L((10.2,(V1+18.6)/2),'corridor',u); L(((CB+XN)/2,19.5),'bathroom',u)
L((6.8,21.0),'living',u); L(((CB+XN)/2,22.0),'kitchen',u)
Dr((11.22,(V1+17.3)/2),1.0,'entrance'); Dr((CB,V1+1.2),0.8); Dr((CB,(BR+18.6)/2),0.8); Dr((10.45,18.6),0.8)
# ---- NE unit 3
u=3
W([(16.04,23.58),(16.04,18.6)],T)
W([(14.01,18.6),(16.04,18.6)],T)
W([(16.04,18.6),(16.04,16.25)],T)
W([(16.04,20.6),(17.6,20.6)],T)
W([(17.6,20.6),(17.6,14.29)],T)
W([(17.6,19.3),(21.49,19.3)],0)
W([(17.6,16.2),(20.34,16.2)],T)
L((14.5,21.5),'bedroom',u); L((19.3,21.8),'living',u); L((18.8,17.8),'kitchen',u)
L((16.8,17.0),'corridor',u); L((15.2,17.6),'bathroom',u); L((18.8,15.2),'storeroom',u)
Dr((16.8,14.27),1.0,'entrance'); Dr((16.04,19.8),0.8); Dr((17.6,20.15),0.8); Dr((16.04,17.3),0.8)
Dr((17.6,15.2),0.7); Dr((17.6,17.6),0.8)
local={'facade':FAC,'walls':walls,'labels':labels,'doors':doors}
json.dump(local,open('local.json','w'))
def r2(p): return [round(p[0],2),round(p[1],2)]
glob={'facade':FAC,
 'walls':[{'path':[r2(tog(p)) for p in w['path']],'thickness':w['thickness']} for w in walls],
 'labels':[dict(l,at=r2(tog(l['at']))) for l in labels],
 'doors':[dict(d,at=r2(tog(d['at']))) for d in doors]}
json.dump(glob,open('layout.json','w'))
