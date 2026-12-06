import json, sys
exec(open('rot.py').read())
D=0.3; P=0.12
walls=[];labels=[];doors=[]
def W(path,t=P): walls.append({'path':[list(p) for p in path],'thickness':t})
def L(at,typ,unit=None):
    x={'at':list(at),'type':typ}
    if unit is not None: x['unit']=unit
    labels.append(x)
def Dr(at,w=0.8,kind='room'): doors.append({'at':list(at),'width':w,'kind':kind})
FN=14.18   # north facade centre (west part)
FN2=15.15  # north facade east part
# ================= WEST GROUP =================
vm=6.75; b=16.1; sx=24.7
W([(0.2,vm),(19.0,vm)],D)
W([(14.29,vm),(14.29,FN)],D)
W([(19.0,5.9),(19.0,FN)],D)
W([(b,2.15),(b,vm)],D)
W([(sx,2.15),(sx,FN)],D)
L((16.6,8.2),'corridor')
Dr((14.29,8.2),1.0,'entrance'); Dr((19.0,8.2),1.0,'entrance'); Dr((15.3,vm),1.0,'entrance')
# unit 0 (W)
u=0
W([(7.9,vm),(7.9,FN)]); W([(7.9,10.35),(14.29,10.35)]); W([(11.0,10.35),(11.0,FN)])
W([(7.9,8.95),(11.0,8.95)]); W([(11.0,vm),(11.0,8.95)])
W([(0.2,9.3),(3.59,9.3),(3.59,vm)],0)
L((2.0,8.2),'kitchen',u); L((5.5,11.5),'living',u); L((9.4,8.0),'bathroom',u)
L((12.6,8.5),'corridor',u); L((9.4,12.0),'bedroom',u); L((12.6,12.0),'bedroom',u)
Dr((11.0,8.0)); Dr((7.9,9.65),0.9); Dr((9.4,10.35)); Dr((12.6,10.35))
# unit 2 (S-mid)
u=2
W([(10.5,2.15),(10.5,vm)]); W([(10.5,4.9),(b,4.9)]); W([(13.95,2.15),(13.95,4.9)])
W([(7.3,2.15),(7.3,4.5),(10.5,4.5)],0)
L((8.9,3.4),'kitchen',u); L((5.0,4.5),'living',u); L((12.2,3.4),'bedroom',u)
L((14.9,3.6),'bathroom',u); L((13.0,5.9),'corridor',u)
Dr((10.5,5.9),0.9); Dr((12.2,4.9)); Dr((14.95,4.9),0.8)
# unit 1 (E)
u=1
W([(20.3,2.15),(20.3,5.9)]); W([(19.0,5.9),(21.3,5.9)]); W([(21.3,5.9),(21.3,FN)])
W([(21.3,9.4),(sx,9.4)]); W([(19.0,11.0),(21.3,11.0)])
W([(20.9,2.2),(sx,2.2)],0)
L((22.6,1.2),'kitchen',u); L((22.8,4.5),'living',u); L((17.5,4.0),'bedroom',u)
L((20.2,8.5),'corridor',u); L((20.2,12.5),'bathroom',u); L((23.0,11.5),'bedroom',u)
Dr((19.7,5.9)); Dr((21.3,7.0),0.9); Dr((21.3,10.2)); Dr((20.2,11.0))
# ================= EAST GROUP =================
exec(open('east.py').read())
lay={'facade':0.45,'walls':walls,'labels':labels,'doors':doors}
json.dump(lay,open('layout_local.json','w'))
def g(p): return list(toG(p))
glay={'facade':0.45,
 'walls':[{'path':[g(p) for p in w['path']],'thickness':w['thickness']} for w in walls],
 'labels':[dict(l,at=g(l['at'])) for l in labels],
 'doors':[dict(x,at=g(x['at'])) for x in doors]}
json.dump(glay,open('layout.json','w'))
