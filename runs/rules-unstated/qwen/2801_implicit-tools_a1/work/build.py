import json
import numpy as np
from geom import to_real

F  = 0.45
TD = 0.40
TP = 0.30
TS = 0.22

BW0 = 0.40    # west rooms start
WB = -2.00    # wall extent into west facade
EB = 15.00    # wall extent into east facade
BW1 = 5.80    # west / spine
BS1 = 7.40    # spine / east
BE1 = 12.60   # east rooms end
STW1 = 8.69   # stair1 west face
STW2 = 8.59   # stair2 west face

A = [0.0, 11.18, 22.06, 33.01, 44.17]
UNITS = [(A[i], A[i+1]) for i in range(4)]

walls, labels, doors = [], [], []
def seg(a1,b1,a2,b2,t): walls.append(([(a1,b1),(a2,b2)], t))
def ring(a0,a1,b0,b1,t): walls.append(([(a0,b0),(a1,b0),(a1,b1),(a0,b1),(a0,b0)], t))
def lab(a,b,typ,u=None): labels.append(((a,b),typ,u))
def dr(a,b,w,k): doors.append(((a,b),w,k))

# demising walls west of stairs, broken around shafts
seg(A[1], WB, A[1], 4.54, TD); seg(A[1], 6.83, A[1], STW1, TD)
seg(A[2], WB, A[2], 5.05, TD); seg(A[2], 6.83, A[2], EB, TD)
seg(A[3], WB, A[3], 4.45, TD); seg(A[3], 6.74, A[3], STW2, TD)

# stair enclosures + entrance doors (on west face, into hall)
seg(9.92,STW1-0.11,12.44,STW1-0.11,TS); dr(10.55,STW1-0.11,1.0,'entrance'); dr(11.85,STW1-0.11,1.0,'entrance')
seg(9.82,STW1,9.82,13.0,TS); seg(12.54,STW1,12.54,13.0,TS)
seg(31.77,STW2-0.11,34.30,STW2-0.11,TS); dr(32.35,STW2-0.11,1.0,'entrance'); dr(33.65,STW2-0.11,1.0,'entrance')
seg(31.67,STW2,31.67,13.0,TS); seg(34.39,STW2,34.39,13.0,TS)

for (sa0,sa1,sb0,sb1) in [(0.38,0.56,5.14,6.93),(11.06,11.25,4.54,6.83),
        (21.79,21.93,5.05,6.80),(22.23,22.40,5.04,6.83),
        (32.92,33.10,4.45,6.74),(43.60,43.78,4.95,6.71)]:
    ring(sa0-0.11,sa1+0.11,sb0-0.11,sb1+0.11,TS)

for u,(a0,a1) in enumerate(UNITS):
    Llen = a1-a0
    seg(a0,BW1,a1,BW1,TP)      # west/spine
    seg(a0,BS1,a1,BS1,TP)      # spine/east
    lab((a0+a1)/2,(BW1+BS1)/2,'corridor',u)   # spine

    # ---- WEST: living | kitchen(open) | bedroom1 | bathroom | storeroom ----
    lv=4.0; kt=1.7; b1=2.9; ba=1.1
    alv=a0+lv; akt=alv+kt; ab1=akt+b1; aba=ab1+ba
    walls.append(([(alv,WB),(alv,BW1)],0.0))   # living/kitchen open
    seg(akt,WB,akt,BW1,TP)
    seg(ab1,WB,ab1,BW1,TP)
    seg(aba,WB,aba,BW1,TP)
    lab((a0+alv)/2,(BW0+BW1)/2,'living',u)
    lab((alv+akt)/2,(BW0+BW1)/2,'kitchen',u)
    lab((akt+ab1)/2,(BW0+BW1)/2,'bedroom',u)
    lab((ab1+aba)/2,(BW0+BW1)/2,'bathroom',u)
    lab(min((aba+a1)/2, a1-0.7),2.5,'storeroom',u)
    dr((a0+alv)/2,BW1,0.9,'room')
    dr((akt+ab1)/2,BW1,0.85,'room')
    dr((ab1+aba)/2,BW1,0.8,'room')
    dr(aba+0.45,BW1,0.8,'room')
    dr(alv,(BW0+BW1)/2,0.9,'room')   # kitchen<->living

    # ---- EAST: hall(at stair end) + bedroom2 + bedroom3 ----
    stw = STW1 if u in (0,1) else STW2
    if u in (0,2):      # stair at north end
        h0,h1 = a1-2.0, a1
        e2a,e2b = a0, a0+4.5
        e3a,e3b = a0+4.5, h0
    else:               # stair at south end
        h0,h1 = a0, a0+2.0
        e2a,e2b = h1, h1+4.5
        e3a,e3b = h1+4.5, a1
    seg(h0,BS1,h0,EB,TP); seg(h1,BS1,h1,EB,TP)
    seg(e2b,BS1,e2b,EB,TP)
    lab((h0+h1)/2,8.0,'corridor',u)   # hall
    lab((e2a+e2b)/2,(BS1+BE1)/2,'bedroom',u)
    lab((e3a+e3b)/2,(BS1+BE1)/2,'bedroom',u)
    dr((h0+h1)/2,BS1,1.1,'room')      # hall->spine
    dr((e2a+e2b)/2,BS1,0.85,'room')
    dr((e3a+e3b)/2,BS1,0.85,'room')
    # entrance door on stair west face into hall (already added globally for stair faces)

def real_pts(pts): return [np.round(to_real(p),2).tolist() for p in pts]
out={'facade':F,'walls':[],'labels':[],'doors':[]}
for pts,t in walls: out['walls'].append({'path':real_pts(pts),'thickness':t})
for ab,typ,u in labels:
    d={'at':np.round(to_real(ab),2).tolist(),'type':typ}
    if u is not None: d['unit']=u
    out['labels'].append(d)
for ab,w,k in doors: out['doors'].append({'at':np.round(to_real(ab),2).tolist(),'width':w,'kind':k})
json.dump(out,open('/home/agent/work/layout_raw.json','w'))
print('walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
