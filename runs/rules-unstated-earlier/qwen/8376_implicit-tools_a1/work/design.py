import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import split

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])
FAC = 0.3
O = np.array([19.99, 0.0])
u = np.array([-0.4457, 0.8951]); u/=np.linalg.norm(u)
v = np.array([0.8951, 0.4457]); v/=np.linalg.norm(v)
def xy(s,t):
    p = O + s*u + t*v
    return (round(float(p[0]),4), round(float(p[1]),4))
def st(p):
    d = np.array(p)-O
    return (float(d@u), float(d@v))
CORES = []
for c in DATA['cores']:
    poly = c['polygon']
    CORES.append((c['type'], Polygon(poly['exterior'], poly.get('holes',[])) if isinstance(poly,dict) else Polygon(poly)))

# ---------------- parameters ----------------
A3   = 8.0     # unit3 main north boundary
K3   = 9.6     # unit3 east block (kitchen) inner t
S0   = 17.9    # landing1 / unit0
S01  = 27.2    # unit0 / unit1
S12  = 33.7    # unit1 / landing2
K2   = 9.8     # unit1 east block (kitchen) inner t
S2   = 38.0    # landing2 / unit2
HW   = 5.0
HE   = 6.6
POCK = 13.5    # stair1 south end

walls=[]; labels=[]; doors=[]
def W(pts,th): walls.append((pts,th))
def L(*a):
    if isinstance(a[0],tuple):
        (s,t),typ = a[0],a[1]; unit = a[2] if len(a)>2 else None
    else:
        s,t,typ = a[0],a[1],a[2]; unit = a[3] if len(a)>3 else None
    labels.append(((s,t),typ,unit))
def D(*a):
    if isinstance(a[0],tuple): (s,t),w,kind = a
    else: s,t,w,kind = a
    doors.append(((s,t),w,kind))
def ring(core,th): W([st(p) for p in core.exterior.coords],th)

# ---------------- demising ----------------
W([(A3,-3.0),(A3,K3)],0.2)
W([(A3,K3),(A3,15.5)],0.12)         # unit3 main / east block (internal, door)
W([(A3,K3),(S0,K3)],0.2)            # east block / landing1 strip
W([(S0,-3.0),(S0,15.5)],0.2)        # landing1 / unit0
W([(S01,-3.0),(S01,15.5)],0.2)      # unit0 / unit1
W([(S12,-3.0),(S12,K2)],0.2)        # unit1 / landing2
W([(S12,K2),(S12,15.5)],0.12)       # unit1 living / east block kitchen (internal, door)
W([(S12,K2),(S2,K2)],0.2)           # east block / landing2
W([(S2,-3.0),(S2,15.5)],0.2)        # landing2 / unit2

# ================= UNIT 3 (5.5: living+4bed+kitchen, 120) =================
HP = 4.2
W([(0.0,HW),(A3,HW)],0.15)                   # main west/east divider
W([(3.6,HW),(3.6,-3.0)],0.12)                # main bed split
W([(A3,HP),(POCK,HP)],0.12)                  # pocket beds north wall
W([(10.6,HP),(10.6,-3.0)],0.12)              # pocket bed3 / bed4
W([(10.6,5.0),(10.6,6.4)],0.12)              # bath west wall
W([(10.6,5.0),(POCK,5.0)],0.12)              # hall strip / bath
W([(A3,6.4),(POCK,6.4)],0.15)                # pocket north wall
W([(POCK,-3.0),(POCK,6.4)],0.15)             # pocket east wall
W([(16.3,K3),(16.3,15.5)],0.12)              # kitchen / store
L((1.8,2.0),'bedroom',3)
L((5.8,2.0),'bedroom',3)
L((9.3,2.0),'bedroom',3)
L((12.0,2.0),'bedroom',3)
L((4.5,8.0),'living',3)
L((9.0,4.6),'corridor',3)
L((12.0,5.7),'bathroom',3)
L((11.0,10.6),'kitchen',3)
L((17.0,10.6),'storeroom',3)
D((A3,8.0),1.0,'entrance')
D((1.8,5.0),0.8,'room'); D((5.8,5.0),0.8,'room')
D((A3,5.6),0.9,'room')                       # living -> pocket hall
D((9.3,4.2),0.8,'room'); D((12.0,4.2),0.8,'room')
D((12.0,5.0),0.8,'room')                     # hall -> bath
D((A3,10.6),0.9,'room')                      # living -> kitchen
D((16.3,10.4),0.7,'room')                    # kitchen -> store
# ================= LANDING 1 =================
W([(16.05,4.35),(16.05,6.4)],0.15)
L((15.0,8.4),'corridor')
ring(CORES[2][1],0.15); ring(CORES[1][1],0.12); ring(CORES[0][1],0.12)
D(16.81,2.5,0.9,'room'); D(15.85,5.3,0.9,'room')
# ================= UNIT 0 (4.5: living+3bed+kitchen, 96) =================
W([(S0,HW),(S01,HW)],0.15)
W([(S0,HE),(S01,HE)],0.12)
W([(20.7,HW),(20.7,-3.0)],0.12)
W([(23.9,HW),(23.9,-3.0)],0.12)
W([(22.5,HE),(22.5,15.5)],0.12)             # living / kitchen
W([(25.0,HE),(25.0,15.5)],0.12)             # kitchen / bath+store
W([(25.0,9.0),(S01,9.0)],0.12)              # bath / store
L((19.3,2.3),'bedroom',0)
L((22.3,2.3),'bedroom',0)
L((25.5,2.6),'bedroom',0)
L((20.2,9.6),'living',0)
L((23.7,9.0),'kitchen',0)
L((26.1,7.6),'bathroom',0)
L((26.1,10.4),'storeroom',0)
L((21.6,5.8),'corridor',0)
D((S0,5.8),1.0,'entrance')
D((19.3,5.0),0.8,'room'); D((22.3,5.0),0.8,'room'); D((25.5,5.0),0.8,'room')
D((20.2,6.6),0.9,'room'); D((23.7,6.6),0.9,'room'); D((25.0,7.6),0.8,'room'); D((26.1,9.0),0.7,'room')
# ================= UNIT 1 (3.5: living+2bed+kitchen, 84) =================
W([(S01,HW),(S12,HW)],0.15)
W([(S01,HE),(S12,HE)],0.12)
W([(30.3,HW),(30.3,-3.0)],0.12)
W([(31.6,HE),(31.6,15.5)],0.12)             # living / bath+store
W([(31.6,8.8),(S12,8.8)],0.12)              # bath / store
L((28.7,2.4),'bedroom',1)
L((32.0,2.4),'bedroom',1)
L((28.7,9.6),'living',1)
L((32.6,7.6),'bathroom',1)
L((32.6,10.0),'storeroom',1)
L((36.4,11.2),'kitchen',1)
L((30.0,5.8),'corridor',1)
D((S12,5.8),1.0,'entrance')                 # landing2 -> hall
D((28.7,5.0),0.8,'room'); D((32.0,5.0),0.8,'room')
D((28.7,6.6),0.9,'room'); D((31.6,7.6),0.8,'room'); D((32.6,8.8),0.7,'room')
D((S12,11.2),0.9,'room')                    # living -> kitchen
# ================= LANDING 2 =================
L((34.4,7.6),'corridor')
ring(CORES[3][1],0.15); ring(CORES[4][1],0.12)
D(37.9,3.5,0.9,'room'); D(36.8,6.8,0.9,'room')
# ================= UNIT 2 (3.5: living+2bed+kitchen, 88) =================
W([(S2,HW),(47.5,HW)],0.15)
W([(S2,HE),(47.5,HE)],0.12)
W([(42.4,HW),(42.4,-3.0)],0.12)
W([(43.1,HE),(43.1,15.5)],0.12)             # living / kitchen
W([(44.3,HE),(44.3,15.5)],0.12)             # kitchen / bath+store
W([(44.3,9.5),(47.5,9.5)],0.12)
L((40.6,2.4),'bedroom',2)
L((44.2,2.4),'bedroom',2)
L((40.6,9.6),'living',2)
L((43.7,9.0),'kitchen',2)
L((45.3,7.8),'bathroom',2)
L((45.8,10.8),'storeroom',2)
L((41.0,5.8),'corridor',2)
D((S2,5.8),1.0,'entrance')
D((40.6,5.0),0.8,'room'); D((44.2,5.0),0.8,'room')
D((40.6,6.6),0.9,'room'); D((43.7,6.6),0.9,'room'); D((44.3,7.8),0.8,'room'); D((45.8,9.5),0.7,'room')
ring(CORES[5][1],0.12)   # shaft2

# ---------------- simulate ----------------
def simulate(verbose=True):
    base = OUT.buffer(-FAC, join_style=2)
    for _,cp in CORES: base = base.difference(cp)
    zeros=[]
    for pts,th in walls:
        ls = LineString([xy(*p) for p in pts])
        if th==0: zeros.append(ls)
        else: base = base.difference(ls.buffer(th/2.0, cap_style=2, join_style=2))
    pieces=[base]
    for zl in zeros:
        nxt=[]
        for p in pieces:
            try: nxt.extend(split(p,zl).geoms)
            except Exception: nxt.append(p)
        pieces=nxt
    rooms=[]
    for p in pieces:
        if p.geom_type=='Polygon': rooms.append(p)
        else: rooms.extend(g for g in p.geoms if g.geom_type=='Polygon')
    res=[]; tot={}; used=set()
    for (pt,typ,unit) in labels:
        q=Point(xy(*pt)); found=None
        for i,r in enumerate(rooms):
            if r.contains(q): found=r; used.add(i); break
        a = found.area if found else None
        res.append((typ,unit,a))
        if a and unit is not None: tot[unit]=tot.get(unit,0)+a
    if verbose:
        for typ,unit,a in res:
            print(f"{str(unit):>4} {typ:10} {round(a,2) if a else 'MISSING':>8}")
        print("totals:", {k:round(v,1) for k,v in sorted(tot.items())})
        print("targets:", {p['unit_index']:p['net_area'] for p in DATA['programme']})
        unl=[r for i,r in enumerate(rooms) if i not in used and r.area>0.3]
        print("unlabeled:", round(sum(r.area for r in unl),1), "n=",len(unl))
        for r in unl:
            c=r.representative_point(); print("   unl", round(r.area,2), [round(z,1) for z in st((c.x,c.y))])
    return rooms,res,tot

if __name__=='__main__':
    simulate()
