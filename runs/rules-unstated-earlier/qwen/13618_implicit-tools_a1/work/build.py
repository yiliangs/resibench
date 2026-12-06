import json
import numpy as np
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
u = np.array([0.89936785, -0.43719271]); v = np.array([0.43719271, 0.89936785])
R = np.array([u, v]); Ri = np.linalg.inv(R)
def st(p): return tuple(R @ np.array(p))
def xy(p):
    q = Ri @ np.array(p); return [round(float(q[0]),2), round(float(q[1]),2)]
outline = Polygon([st(p) for p in data['outline']])
cores = [Polygon([st(p) for p in c['polygon']]) for c in data['cores']]
stairA, stairB, stairC = cores
FAC = 0.2
UCbot = 29.62; TOP = 30.87
b2 = 6.4
stubC_s0, stubC_s1 = 14.2, 15.41
stubB_s0 = 27.0
UC_s0, UC_s1 = -2.26, 39.0

walls=[]; labels=[]; doors=[]
def _ext(pts, e=0.6):
    pts=[list(p) for p in pts]
    if len(pts)>=2:
        a,b=np.array(pts[0]),np.array(pts[1])
        d=(a-b); n=np.linalg.norm(d)
        if n>0: pts[0]=list(a+d/n*e)
        a,b=np.array(pts[-1]),np.array(pts[-2])
        d=(a-b); n=np.linalg.norm(d)
        if n>0: pts[-1]=list(a+d/n*e)
    return pts
def W(pts, th=0.1): walls.append((_ext(pts),th))
def L(at,typ,unit=None): labels.append((at,typ,unit))
def D(at,w=0.9,k='room'): doors.append((at,w,k))
def seg(s0,t0,s1,t1,th=0.1): W([(s0,t0),(s1,t1)],th)
def V(s,t1,th=0.1): seg(s,17.8,s,t1,th)   # internal vertical wall, bottom embedded in facade

# ===== macro walls =====
seg(-1.14,UCbot, stubC_s0,UCbot,0.15)          # UC bottom over unit2/unit3
seg(stubC_s1,UCbot, stubB_s0,UCbot,0.15)        # UC bottom over unit0
seg(31.97,UCbot, UC_s1,UCbot,0.15)             # UC bottom over unit4
seg(-1.14,20.94, -1.14,UCbot,0.15)             # stairA east + stubA east (unit2 side)
seg(-2.26,21.87, -2.26,UCbot,0.15)             # stairA notch west + stubA west (unit1 side)
V(b2,UCbot,0.15)                   # unit2|unit3
seg(13.01,20.97, 13.01,23.5,0.15)              # stairC west core
seg(stubC_s0,23.5, stubC_s0,UCbot,0.15)        # stubC west (unit3 side)
seg(15.41,20.97, 15.41,UCbot,0.15)             # stairC east + stubC east (unit0 side)
seg(stubB_s0,23.5, stubB_s0,UCbot,0.15)        # stubB west (unit0 side)
seg(stubB_s0,23.5, 29.57,23.5,0.15)            # stubB bottom over unit0 lower
seg(29.57,21.0, 29.57,23.5,0.15)              # stairB west core
seg(31.97,21.0, 31.97,UCbot,0.15)             # stairB east + stubB east (unit4 side)
seg(-3.55,20.94, -1.14,20.94,0.15)            # stairA bottom core
seg(-3.55,20.94, -3.55,21.87,0.15)            # stairA west lower core
seg(-3.55,21.87, -2.26,21.87,0.15)            # notch bottom core
seg(-2.26,23.69, -1.14,23.69,0.15)            # stairA top core (door->stubA)
seg(13.01,23.5, 15.41,23.5,0.15)              # stairC top core (door->stubC)
seg(29.57,23.5, 31.97,23.5,0.15)              # stairB top core (door->stubB)
seg(UC_s1,UCbot, UC_s1,TOP,0.15)              # UC east end
seg(UC_s0,UCbot, UC_s0,TOP,0.15)              # UC west end (unit1 kitchen side)
# public labels
L((10.0,30.25),'corridor'); L((-1.7,27.0),'corridor')
L((14.8,27.0),'corridor'); L((30.0,27.0),'corridor')
# stair->stub doors
D((-1.7,23.69),0.9,'room'); D((15.0,23.5),0.9,'room'); D((30.8,23.5),0.9,'room')

# ===== rooms: (unit,type,s0,t0,s1,t1) non-overlapping grids =====
rooms=[]
def Rm(unit,typ,s0,t0,s1,t1): rooms.append((unit,typ,s0,t0,s1,t1))
# unit2  s[-1.14,6.4]
Rm(2,'corridor',2.4,19.7,3.6,29.62)
Rm(2,'living',-1.14,23.0,2.4,29.62)
Rm(2,'bedroom',-1.14,19.7,2.4,23.0)
Rm(2,'kitchen',3.6,26.0,6.4,29.62)
Rm(2,'bedroom',3.6,22.0,6.4,26.0)
Rm(2,'bathroom',3.6,19.7,5.0,22.0)
Rm(2,'storeroom',5.0,19.7,6.4,22.0)
V(2.4,29.62); V(3.6,29.62)
seg(-1.14,23.0,2.4,23.0); seg(3.6,22.0,6.4,22.0); seg(3.6,26.0,6.4,26.0)
V(5.0,22.0)
# unit3  s[6.4,13.01]+above stairC s[13.01,14.2] t[23.5,29.62]
Rm(3,'corridor',9.4,19.7,10.6,29.62)
Rm(3,'living',6.4,23.0,9.4,29.62)
Rm(3,'bedroom',6.4,19.7,9.4,23.0)
Rm(3,'kitchen',10.6,26.0,13.01,29.62)
Rm(3,'bedroom',10.6,22.5,14.2,26.0)
Rm(3,'bathroom',10.6,19.7,12.0,22.5)
Rm(3,'storeroom',12.0,19.7,13.01,22.5)
Rm(3,'dining',13.01,26.0,14.2,29.62)
V(9.4,29.62); V(10.6,29.62)
seg(6.4,23.0,9.4,23.0); seg(10.6,22.5,14.2,22.5); seg(10.6,26.0,14.2,26.0)
V(12.0,22.5)
seg(13.01,26.0,13.01,29.62,0.0)   # open-plan kitchen|dining above stairC
# unit0  s[15.41,29.57]
Rm(0,'corridor',21.0,19.7,22.4,29.62)
Rm(0,'living',15.41,23.5,21.0,29.62)
Rm(0,'bedroom',15.41,19.7,18.2,23.5)
Rm(0,'bedroom',18.2,19.7,21.0,23.5)
Rm(0,'kitchen',22.4,26.5,25.5,29.62)
Rm(0,'bedroom',22.4,23.0,25.5,26.5)
Rm(0,'bathroom',22.4,19.7,24.0,23.0)
Rm(0,'bathroom',24.0,19.7,25.5,23.0)
Rm(0,'bedroom',25.5,19.7,29.57,23.5)
Rm(0,'storeroom',25.5,23.5,27.0,29.62)
V(21.0,29.62); V(22.4,29.62)
seg(15.41,23.5,21.0,23.5); V(18.2,23.5)
seg(22.4,23.0,25.5,23.0); seg(22.4,26.5,25.5,26.5)
V(25.5,29.62); V(24.0,23.0)
seg(25.5,23.5,29.57,23.5)
# unit4  s[31.97,~39]
Rm(4,'corridor',34.5,19.7,35.7,29.62)
Rm(4,'living',31.97,23.7,34.5,29.62)
Rm(4,'bedroom',31.97,19.7,34.5,23.7)
Rm(4,'kitchen',35.7,25.0,39.0,29.62)
Rm(4,'bathroom',35.7,22.0,37.5,25.0)
Rm(4,'storeroom',37.5,22.0,39.0,25.0)
Rm(4,'dining',35.7,19.7,39.0,22.0)
V(34.5,29.62); V(35.7,29.62)
seg(31.97,23.7,34.5,23.7); seg(35.7,22.0,40.0,22.0); seg(35.7,25.0,40.0,25.0)
seg(37.5,22.0,37.5,25.0)
# unit1  west wraps stairA
Rm(1,'living',-7.5,24.0,-3.55,30.87)
Rm(1,'bedroom',-7.5,19.7,-3.55,24.0)
Rm(1,'bedroom',-10.0,24.0,-7.5,30.87)
Rm(1,'bathroom',-10.0,19.7,-7.5,24.0)
Rm(1,'kitchen',-3.55,25.5,-2.26,30.87)
Rm(1,'corridor',-3.55,23.69,-2.26,25.5)
Rm(1,'storeroom',-3.55,21.87,-2.26,23.69)
V(-7.5,30.87); seg(-3.55,21.87,-3.55,30.87)
seg(-10.0,24.0,-3.55,24.0)
seg(-3.55,25.5,-2.26,25.5); seg(-3.55,23.69,-2.26,23.69)

# ===== labels =====
for unit,typ,s0,t0,s1,t1 in rooms:
    L(((s0+s1)/2,(max(t0,20.9)+min(t1,29.5))/2),typ,unit)

# ===== doors =====
# entrances (unit -> UC)
D((3.0,UCbot),1.0,'entrance')     # unit2 hall
D((10.0,UCbot),1.0,'entrance')    # unit3 hall
D((21.7,UCbot),1.0,'entrance')    # unit0 hall
D((35.1,UCbot),1.0,'entrance')    # unit4 hall
D((UC_s0,30.2),1.0,'entrance')    # unit1 kitchen -> UC west end
# unit2 room doors (hall s2.4..3.6 connects west & east)
D((2.4,26.0),0.85); D((2.4,21.0),0.85)          # living, bedroom west
D((3.6,27.5),0.85); D((3.6,24.0),0.85)          # kitchen, bedroom2 east
D((3.6,20.8),0.85)                               # bathroom east (via hall bottom)
D((5.0,20.8),0.85)                               # storeroom from bathroom? better from hall: hall ends s3.6
# unit3
D((9.4,26.0),0.85); D((9.4,21.0),0.85)
D((10.6,27.5),0.85); D((10.6,24.0),0.85)
D((10.6,20.8),0.85); D((12.0,20.8),0.85)
# unit0
D((21.0,26.5),0.85); D((21.0,21.5),0.85)        # living, bed2 west
D((18.2,21.5),0.85)                              # bed1 from bed2
D((22.4,28.0),0.85); D((22.4,24.5),0.85)        # kitchen, bed3 east
D((22.4,21.0),0.85)                              # bath1
D((24.0,21.0),0.85)                              # bath2 from bath1
D((25.5,25.0),0.85)                              # bed3 <-> storeroom
D((25.5,21.5),0.85)                              # bath2 <-> bed4
D((26.2,23.5),0.85)                              # storeroom <-> bed4
# unit4
D((34.5,26.0),0.85); D((34.5,21.0),0.85)
D((35.7,27.0),0.85); D((35.7,23.5),0.85); D((35.7,20.8),0.85)
D((37.5,23.5),0.85)
# unit1
D((-3.55,25.0),0.85)    # living <-> hall/kitchen side (s=-3.55 t24..30.87 living east edge; hall s-3.55..-2.26 t23.69..26.5)
D((-3.55,28.0),0.85)    # living <-> kitchen
D((-3.55,22.5),0.85)    # bedroom1 <-> storeroom? bedroom1 s-7.5..-3.55 t19.7..24 ; storeroom s-3.55..-2.26 t21.87..23.69 share s=-3.55 t21.87..23.69
D((-7.5,27.0),0.85)     # bed2 <-> living
D((-7.5,21.5),0.85)     # bath <-> bedroom1
D((-5.0,24.0),0.85)     # living <-> bedroom1

out={'facade':FAC,
     'walls':[{'path':[xy(p) for p in path],'thickness':th} for path,th in walls],
     'labels':[{'at':xy(at),'type':typ,**({'unit':unit} if unit is not None else {})} for at,typ,unit in labels],
     'doors':[{'at':xy(at),'width':w,'kind':k} for at,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
print('walls',len(walls),'labels',len(labels),'doors',len(doors))
