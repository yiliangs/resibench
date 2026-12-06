import json, sys
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
F=0.3
P=0.12; D=0.25
Y12=float(sys.argv[1]) if len(sys.argv)>1 else 20.6
walls=[]; labels=[]; doors=[]
def W(path,t=P): walls.append({'path':[list(p) for p in path],'thickness':t,'local':True})
def L(at,typ,unit=None):
    d={'at':list(at),'type':typ}
    if unit is not None: d['unit']=unit
    labels.append(d)
def Dr(at,w=0.8,kind='room'): doors.append({'at':list(at),'width':w,'kind':kind})
# ---- core rings (global)
def ring(poly,t):
    r=Polygon(poly).buffer(t/2-0.01,join_style=2,mitre_limit=10).exterior
    cs=list(r.coords)
    walls.append({'path':[list(p) for p in cs],'thickness':t,'local':False})
ring(C['st1'],D); ring(C['st2'],D); ring(C['sh'],0.12)
# ================= UNIT 0 =================
W([(10.4,0.66),(17.05,0.66)],0.3)          # loggia line
W([(11.0,10.28),(15.0,10.28)],D)           # demising 0|1 strip
W([(16.74,0.66),(16.74,6.5)])              # kitchen/living | bath/hall
W([(16.74,3.9),(20.0,3.9)])                # bath top
W([(20.0,0.66),(20.0,10.28)])              # C|D
W([(20.0,5.4),(23.4,5.4)])                 # bed1|bed2
W([(11.0,6.5),(16.74,6.5)])                # living | bed3/hall
W([(18.2,6.5),(20.0,6.5)])                 # hall|shower
W([(15.4,6.5),(15.4,10.28)])               # bed3|hall
W([(18.2,6.5),(18.2,10.28)])               # hall|shower
W([(15.4,8.2),(16.8,8.2),(16.8,10.28)])    # storeroom
W([(14.6,0.66),(14.6,4.7),(16.74,4.7)],0)  # kitchen open
L((12.9,3.0),'living',0); L((15.7,2.5),'kitchen',0); L((18.4,2.3),'bathroom',0)
L((21.6,3.0),'bedroom',0); L((21.6,7.8),'bedroom',0); L((17.5,5.2),'corridor',0)
L((13.3,8.3),'bedroom',0); L((16.1,9.2),'storeroom',0); L((19.1,8.3),'bathroom',0)
L((13.7,-0.2),'balcony',0)
Dr((17.5,10.28),1.0,'entrance'); Dr((15.4,7.2)); Dr((16.8,9.2),0.7); Dr((18.2,7.4))
Dr((16.74,5.6),0.9); Dr((18.4,3.9)); Dr((20.0,4.6)); Dr((20.0,6.0)); Dr((12.8,0.66),0.9)
# ================= UNIT 1 =================
LX=18.6; LY=16.2
yw = 9.06 if Y12<19.8 else 8.17
ye = 21.45 if Y12<20.13 else 20.56
W([(yw,Y12),(ye,Y12)],D)                   # demising 1|2
W([(12.4,10.28),(12.4,Y12)])
W([(12.4,12.92),(14.9,12.92)])
W([(9.25,15.0),(12.4,15.0)])
W([(13.8,14.6),(15.9,14.6)])
W([(13.8,14.6),(13.8,Y12)])
W([(12.4,17.0),(13.8,17.0)])
W([(15.9,12.86),(15.9,14.6)])
W([(15.9,14.6),(15.9,15.4),(LX,15.4)],0)
W([(LX,12.86),(LX,LY),(21.45,LY)],0.2)
L((10.9,12.8),'bedroom',1); L((13.6,11.6),'bathroom',1); L((14.2,13.8),'corridor',1)
L((10.8,17.5),'bedroom',1); L((13.1,(17+Y12)/2),'storeroom',1); L((17.2,14.0),'kitchen',1)
L((19.9,14.6),'balcony',1); L((17.0,(LY+Y12)/2+0.2),'living',1)
Dr((15.42,12.86),0.8,'entrance'); Dr((12.4,14.0)); Dr((13.6,12.92)); Dr((12.4,16.0))
Dr((13.1,17.0),0.7); Dr((14.85,14.6),0.9); Dr((19.9,LY),0.9)
# ================= UNIT 2 =================
W([(6.4,26.0),(10.695,26.0),(10.695,29.56)],D)   # demising 2|3
W([(13.2,23.0),(13.2,29.56)])
W([(15.2,23.0),(15.2,29.56)])
W([(10.695,26.6),(13.2,26.6)])
W([(13.2,23.0),(20.56,23.0)],0.15)
W([(15.0,Y12),(15.0,23.0)],0.2)
W([(15.2,26.2),(20.56,26.2)])
W([(15.2,28.0),(16.6,28.0),(16.6,29.56)])
W([(10.695,26.0),(10.695,24.0),(13.2,24.0)],0)
W([(8.17,22.4),(10.6,22.4),(10.6,Y12)],0.2)
L((9.0,24.5),'living',2); L((12.0,25.2),'kitchen',2); L((9.4,21.2),'balcony',2); L((12.0,28.0),'bathroom',2)
L((14.2,26.0),'corridor',2); L((17.8,24.6),'bedroom',2); L((18.2,27.8),'bedroom',2)
L((15.9,28.7),'storeroom',2); L((18.7,(Y12+23)/2),'balcony',2)
Dr((14.2,29.55),1.0,'entrance'); Dr((13.2,28.0)); Dr((15.2,24.5)); Dr((15.2,27.2)); Dr((15.2,28.7),0.7)
Dr((14.2,23.0),0.9); Dr((10.6,21.6),0.9); Dr((15.0,(Y12+23)/2),0.9)
# ================= UNIT 3 =================
W([(8.2,29.92),(8.2,35.3)])                # west wet column | hall
W([(6.3,29.92),(10.695,29.92)])           # bed3 top (west facade 6.16 at this v? )
W([(5.1,32.6),(8.2,32.6)])                 # bath|shower
W([(4.95,35.3),(12.6,35.3)])               # bedrooms bottom
W([(9.4,35.3),(9.4,39.3)])                 # bed2|bed1
W([(12.6,32.18),(12.6,39.3)])              # hall/bed1 | living
W([(11.0,35.3),(11.0,34.0),(12.6,34.0)])      # storeroom
W([(14.5,32.18),(14.5,34.6),(17.3,34.6)],0)# kitchen open
L((8.6,27.9),'bedroom',3); L((6.7,31.2),'bathroom',3); L((6.7,33.9),'bathroom',3)
L((10.6,33.0),'corridor',3); L((11.8,34.65),'storeroom',3); L((7.0,37.2),'bedroom',3)
L((10.8,37.2),'bedroom',3); L((14.8,37.0),'living',3); L((15.8,33.4),'kitchen',3)
Dr((11.5,32.18),1.0,'entrance'); Dr((9.3,29.92)); Dr((8.2,31.2)); Dr((8.2,33.05),0.7)
Dr((11.8,34.0),0.7); Dr((8.8,35.3)); Dr((10.2,35.3)); Dr((12.6,33.0),0.9)

def G(p): x,y=toG(p); return [round(x,2),round(y,2)]
out={'facade':F,'walls':[],'labels':[],'doors':[]}
for w in walls:
    pts=[G(p) for p in w['path']] if w['local'] else [[round(a,2) for a in p] for p in w['path']]
    out['walls'].append({'path':pts,'thickness':w['thickness']})
for l in labels:
    d=dict(l); d['at']=G(l['at']); out['labels'].append(d)
for d in doors:
    e=dict(d); e['at']=G(d['at']); out['doors'].append(e)
json.dump(out,open('layout.json','w'))
