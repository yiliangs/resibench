import json
from geo import to_global

FAC = 0.3
W = []
def wall(pts, th): W.append((pts, th))

# ===== unit0 / unit1 boundary north wing s=13.0 (t 0..5.15) =====
wall([(13.0,0.0),(13.0,5.15)], 0.2)
# unit0 north internals
wall([(4.2,0.0),(4.2,5.15)], 0.15)        # bed1|bed2
wall([(8.5,0.0),(8.5,3.65)], 0.15)        # bed2|bath0
wall([(10.3,0.0),(10.3,3.65)], 0.15)      # bath0|stor0
wall([(4.2,3.65),(13.0,3.65)], 0.15)      # bath0/stor0 | hall0  (hall0 s4.2..10.3)
wall([(10.3,3.65),(10.3,5.15)], 0.15)     # hall0 | stor0 south part? stor0 t<=3.65 ; this closes hall0 east
# hall0 south t=5.15 open to living s4.2..8.7 ; closed s8.7..10.3 (abuts corridor)
wall([(4.2,5.15),(8.7,5.15)], 0.0)
wall([(8.7,5.15),(10.3,5.15)], 0.15)
# bed2 south t=5.15 s4.2..8.5 open? bed2 door to living -> wall with door
wall([(8.5,5.15),(8.7,5.15)], 0.15)
# unit0 middle living boundary east s=8.7 (corridor west) t5.15..9.4
wall([(8.7,5.15),(8.7,9.4)], 0.15)
# stair walls (core s3.67..6.96 t8.73..11.24)
wall([(3.67,8.73),(6.96,8.73)], 0.2)      # north (unit0 living)
wall([(3.67,8.73),(3.67,11.24)], 0.2)     # west
wall([(3.67,11.24),(6.96,11.24)], 0.2)    # south (unit1)
# living0 south pockets boundary t=9.4 west of stair (unit1 below)
wall([(2.07,9.4),(3.67,9.4)], 0.2)
# living0 / kitchen0 open dividers
wall([(6.5,5.15),(6.5,7.2)], 0.0)
wall([(6.5,7.2),(8.7,7.2)], 0.0)
# ===== public corridor =====
# north branch s8.7..10 t5.15..9.4 ; east leg t9.4..10.7 s6.96..10 ; south branch s8.7..10 t10.7..13.16
wall([(10.0,5.15),(10.0,9.4)], 0.15)      # north branch east (unit1 living)
wall([(6.96,9.4),(8.7,9.4)], 0.15)        # east leg north (living0 pocketE)
wall([(10.0,9.4),(10.0,10.7)], 0.15)      # east leg east (unit1)
wall([(6.96,10.7),(8.7,10.7)], 0.15)      # east leg south (unit1 hall)
wall([(8.7,10.7),(8.7,13.16)], 0.15)      # south branch west (unit1 hall)
wall([(10.0,10.7),(10.0,13.16)], 0.15)    # south branch east (unit1 hall)
# corridor south end t=13.16 open to living1? living1 s>=10; corridor s8.7..10 ends at hall1 (unit1). entrance unit1 on north branch east wall s10 t8.
# ===== unit1 =====
# bath1 north-east [13,15.26]x[0.3,5.15]
wall([(13.0,5.15),(15.56,5.15)], 0.15)    # bath1 | living1
# living1 [10,15.26]x[5.15,9.4] ; kitchen1 open [10,15.26]x[9.4,11.23]
wall([(10.0,9.4),(15.56,9.4)], 0.0)       # living1|kitchen1 open
# east step boundary t=11.23/11.61 facade handles; kitchen1 south t=11.23 -> hall1 connector
wall([(10.0,11.23),(15.56,11.23)], 0.15)  # kitchen1 | hall1/bath? south of kitchen1 is hall1 connector s10..12.5 and bath? s12.5..14.03
# hall1 [2.07,12.5]x[11.5,13.16] + connector [10,12.5]x[11.23,11.5]
wall([(2.07,11.5),(10.0,11.5)], 0.15)     # hall1 north (west part) ; bath2 above west
wall([(12.5,11.23),(12.5,13.16)], 0.15)   # hall1 east | bath3? bath3 s>=11.5 t>=13.16 ; east of hall1 t11.23..13.16 s12.5..14.03 = ?
wall([(2.07,13.16),(14.03,13.16)], 0.15)  # hall1 | south wing bedrooms
# bath2 west of stair [2.07,3.67]x[9.4,11.5]
wall([(3.67,9.4),(3.67,11.5)], 0.15)      # bath2 east (stair west wall already 3.67 to 11.24; extend)
wall([(2.07,11.5),(3.67,11.5)], 0.15)
# south wing bedrooms
wall([(1.6,13.16),(1.6,18.06)], 0.15)
wall([(4.9,13.16),(4.9,18.06)], 0.15)
wall([(8.2,13.16),(8.2,18.06)], 0.15)
wall([(11.5,13.16),(11.5,18.06)], 0.15)
# region east of hall1 [12.5,14.03]x[11.23,13.16] -> storeroom1
wall([(12.5,11.23),(14.03,11.23)], 0.15)

LABELS = [
 ((2.2,2.5),'bedroom',0),
 ((6.3,2.5),'bedroom',0),
 ((9.4,1.8),'bathroom',0),
 ((11.6,1.8),'storeroom',0),
 ((7.0,4.4),'corridor',0),
 ((4.0,7.0),'living',0),
 ((7.6,6.0),'kitchen',0),
 ((14.2,2.5),'bathroom',1),
 ((12.5,7.0),'living',1),
 ((12.5,10.3),'kitchen',1),
 ((7.0,12.4),'corridor',1),
 ((2.9,10.4),'bathroom',1),
 ((0.0,15.5),'bedroom',1),
 ((3.2,15.5),'bedroom',1),
 ((6.5,15.5),'bedroom',1),
 ((9.8,15.5),'bedroom',1),
 ((12.8,15.5),'bathroom',1),
 ((13.2,12.2),'storeroom',1),
 ((9.35,7.0),'corridor',None),
]
DOORS = [
 ((8.7,8.0),1.0,'entrance'),    # unit0 living
 ((10.0,8.0),1.0,'entrance'),   # unit1 living
 ((4.2,4.4),0.85,'room'),       # bed1-hall0
 ((6.3,5.15),0.85,'room'),      # bed2-living0
 ((9.4,3.65),0.85,'room'),      # bath0-hall0
 ((10.3,4.4),0.85,'room'),      # stor0-hall0
 ((13.0,3.0),0.85,'room'),      # bath1-? west wall s13 borders unit0 stor0! bath1 door should be t5.15 to living1
 ((12.5,10.0),1.4,'room'),      # kitchen1-hall1 connector? 
 ((3.0,11.5),0.85,'room'),      # bath2-hall1
 ((0.0,13.16),0.85,'room'),     # bedA-hall1
 ((3.2,13.16),0.85,'room'),
 ((6.5,13.16),0.85,'room'),
 ((9.8,13.16),0.85,'room'),
 ((12.8,13.16),0.85,'room'),    # bath3-hall1
 ((12.5,12.2),0.85,'room'),     # stor1-hall1
]

def build():
    walls=[{'path':[to_global(*p) for p in pts],'thickness':th} for pts,th in W]
    labels=[]
    for (s,t),typ,u in LABELS:
        d={'at':list(to_global(s,t)),'type':typ}
        if u is not None: d['unit']=u
        labels.append(d)
    doors=[{'at':list(to_global(s,t)),'width':w,'kind':k} for (s,t),w,k in DOORS]
    return {'facade':FAC,'walls':walls,'labels':labels,'doors':doors}

if __name__=='__main__':
    json.dump(build(), open('layout.json','w'), indent=1)
    print('wrote')
