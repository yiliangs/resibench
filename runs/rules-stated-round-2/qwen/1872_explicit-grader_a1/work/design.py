import json, math
import numpy as np
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
from framework import *
from check import check_room, facade_len

walls=[]; labels=[]; doors=[]
def W(path,th=0.12): walls.append((path,th))
def L(at,typ,unit=None):
    d={'at':at,'type':typ}
    if unit is not None: d['unit']=unit
    labels.append(d)
def D(at,width,kind): doors.append({'at':at,'width':width,'kind':kind})

# demising at stair-edge-adjacent cuts (partition2)
for s,t0,t1 in [(6.4,0.3,8.34),(14.3,0.3,11.34),(21.2,0.3,7.05),(28.3,0.3,11.31),(35.2,0.3,8.3)]:
    W([(s,t0),(s,t1)],0.2)
for typ,g in cores:
    coords=list(g.exterior.coords)
    for i in range(len(coords)-1):
        a=coords[i]; b=coords[i+1]
        if math.hypot(a[0]-b[0],a[1]-b[1])<0.02: continue
        th=0.2 if abs(a[0]-b[0])>abs(a[1]-b[1]) else 0.12
        W([a,b],th)

def unit35(sL,sR,sStrip,t0,tTop,side,ent_s,ent_t,stair_bot,uid):
    Wd=sR-sL
    bed_top=t0+4.6; hh_top=t0+5.7; liv_bot=tTop-3.3
    if side=='R':
        bs=sL+0.547*Wd; kr=sL+0.38*Wd; hv=sL+0.796*Wd
        W([(bs,t0),(bs,bed_top)])
        W([(sL,bed_top),(sStrip,bed_top)])
        W([(sR,hh_top),(sR,stair_bot)])
        W([(sR,hh_top),(sStrip,hh_top)])
        W([(kr,bed_top),(kr,liv_bot)])
        W([(kr,hh_top),(hv,hh_top)])
        W([(hv,hh_top),(hv,liv_bot)])
        W([(kr,liv_bot),(hv,liv_bot)])
        W([(sL-0.12,liv_bot),(kr,liv_bot)],0)
        W([(hv,liv_bot),(sR+0.12,liv_bot)],0)
        L([(sL+kr)/2,(bed_top+liv_bot)/2],'kitchen',uid)
        L([(kr+hv)/2,(hh_top+liv_bot)/2],'bathroom',uid)
        L([(hv+sR)/2,(bed_top+liv_bot)/2],'corridor',uid)
        D([hv,(hh_top+liv_bot)/2],0.9,'room')
        D([(kr+bs)/2,bed_top],0.9,'room')
        D([(bs+sR)/2,bed_top],0.9,'room')
        D([(sR+sStrip)/2,bed_top],0.9,'room')
        L([(sL+sR)/2,(liv_bot+tTop)/2],'living',uid)
        L([(sL+bs)/2,(t0+bed_top)/2],'bedroom',uid)
        L([(bs+sStrip)/2,(t0+bed_top)/2],'bedroom',uid)
    else:
        bs=sR-0.547*Wd; kr=sR-0.38*Wd; hv=sR-0.796*Wd
        W([(bs,t0),(bs,bed_top)])
        W([(sStrip,bed_top),(sR,bed_top)])
        W([(sL,hh_top),(sL,stair_bot)])
        W([(sStrip,hh_top),(sL,hh_top)])
        W([(kr,bed_top),(kr,liv_bot)])
        W([(hv,hh_top),(kr,hh_top)])
        W([(hv,hh_top),(hv,liv_bot)])
        W([(hv,liv_bot),(kr,liv_bot)])
        W([(kr,liv_bot),(sR+0.12,liv_bot)],0)
        W([(sL-0.12,liv_bot),(hv,liv_bot)],0)
        L([(kr+sR)/2,(bed_top+liv_bot)/2],'kitchen',uid)
        L([(hv+kr)/2,(hh_top+liv_bot)/2],'bathroom',uid)
        L([(sL+hv)/2,(bed_top+liv_bot)/2],'corridor',uid)
        D([hv,(hh_top+liv_bot)/2],0.9,'room')
        D([(bs+kr)/2,bed_top],0.9,'room')
        D([(sL+bs)/2,bed_top],0.9,'room')
        D([(sL+sStrip)/2,bed_top],0.9,'room')
        L([(sL+sR)/2,(liv_bot+tTop)/2],'living',uid)
        L([(bs+sR)/2,(t0+bed_top)/2],'bedroom',uid)
        L([(sStrip+bs)/2,(t0+bed_top)/2],'bedroom',uid)
    D([ent_s,ent_t],0.95,'entrance')

unit35(0.3,6.08,6.34,0.3,12.55,'R',6.08,10.4,8.34,0)
unit35(14.4,20.02,21.14,0.34,11.34,'R',20.02,10.4,7.05,2)
unit35(22.32,28.2,21.26,0.34,11.32,'L',22.32,10.4,7.05,3)
unit35(28.4,33.88,35.14,0.3,11.31,'R',33.88,10.4,8.3,4)

# ---- UNIT 1 (4.5-room) ----
u=1
W([(9.96,0.3),(9.96,4.7)])
W([(12.5,0.3),(12.5,4.7)])
W([(6.5,4.7),(14.2,4.7)])
W([(6.5,4.7),(6.5,8.34)])
W([(9.3,5.73),(9.3,7.05)])
W([(11.0,5.73),(11.0,7.05)])
W([(12.7,4.7),(12.7,7.05)])
W([(9.3,5.73),(12.7,5.73)])
W([(11.0,7.05),(14.2,7.05)])
W([(11.78,7.05),(11.78,11.35)],0.1)
W([(9.3,7.05),(11.0,7.05)],0)
W([(8.38,7.05),(9.3,7.05)],0)
W([(8.44,7.05),(8.44,8.34)])
L([10.1,9.1],'living',u)
L([13.0,9.1],'bedroom',u)
L([8.0,2.5],'bedroom',u)
L([11.0,2.5],'bedroom',u)
L([13.2,2.5],'bathroom',u)
L([10.1,6.3],'kitchen',u)
L([11.8,6.3],'bathroom',u)
L([8.0,6.3],'corridor',u)
L([13.4,5.8],'storeroom',u)
D([8.44,10.0],0.95,'entrance')
D([8.7,4.7],0.9,'room')
D([11.0,4.7],0.9,'room')
D([12.6,4.7],0.9,'room')
D([11.6,5.73],0.9,'room')
D([11.78,9.0],0.9,'room')
D([12.7,5.2],0.9,'room')

# ---- UNIT 5 (4.5-room) ----
u=5
W([(39.56,0.3),(39.56,4.7)])
W([(35.3,4.7),(42.05,4.7)])
W([(37.26,5.6),(37.26,7.6)])
W([(37.26,5.6),(42.05,5.6)])
W([(39.8,5.6),(39.8,7.6)])
W([(37.26,7.6),(42.05,7.6)])
W([(39.63,7.6),(39.63,9.0)],0.08)
W([(36.2,7.6),(37.26,7.6)])
W([(36.36,7.6),(36.36,8.3)])
W([(37.56,7.6),(37.56,9.0)])
W([(37.56,9.0),(39.63,9.0)],0)
W([(39.63,7.6),(39.63,12.64)],0.08)
L([38.0,10.8],'living',u)
L([40.8,10.0],'bedroom',u)
L([37.4,2.5],'bedroom',u)
L([40.8,2.5],'bedroom',u)
L([38.5,6.5],'bathroom',u)
L([40.8,6.5],'bathroom',u)
L([38.5,8.3],'kitchen',u)
L([36.5,6.0],'corridor',u)
D([36.3,10.8],0.95,'entrance')
D([36.8,7.6],0.9,'room')
D([37.4,4.7],0.9,'room')
D([40.8,4.7],0.9,'room')
D([38.5,5.6],0.9,'room')
D([40.8,5.6],0.9,'room')
D([39.63,10.0],0.9,'room')

rooms,polys,free=build(walls,labels,doors)
net={}
for r in rooms:
    u=r['label'].get('unit')
    if u is not None and r['label']['type']!='balcony': net[u]=net.get(u,0)+r['area']
    errs=check_room(r)
    if errs: print('UNIT',u,r['label']['type'],errs)
for u in sorted(net): print('unit',u,'net',round(net[u],1))
labpts=[Point(l['at']) for l in labels]
unlab=[p for p in polys if not any(p.covers(pt) for pt in labpts)]
print('unlabeled',round(sum(p.area for p in unlab),2))
for p in unlab:
    if p.area>0.4: print('  ',round(p.area,2),[round(x,1) for x in p.bounds])
