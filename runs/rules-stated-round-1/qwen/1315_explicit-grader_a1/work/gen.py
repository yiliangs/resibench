import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

d = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(d['outline'])
CORES = [Polygon(c['polygon']) for c in d['cores']]
FAC = 0.30
TH = 3.6
CEN = (12.0, 12.0)
# design frame = real rotated by -TH ; we design axis-aligned here, rotate back +TH
INSET = affinity.rotate(OUT, -TH, origin=CEN).buffer(-FAC/2)
TU = 0.15
TI = 0.12

def rot(p):  # design -> real
    a=math.radians(TH); x=p[0]-CEN[0]; y=p[1]-CEN[1]
    return (CEN[0]+x*math.cos(a)-y*math.sin(a), CEN[1]+x*math.sin(a)+y*math.cos(a))
def rdir(v):
    a=math.radians(TH); L=math.hypot(*v); v=(v[0]/L,v[1]/L)
    return (math.cos(a)*v[0]-math.sin(a)*v[1], math.sin(a)*v[0]+math.cos(a)*v[1])

walls=[]; labels=[]; doors=[]
def clip_facade(p_from, p_dir):
    a=(p_from[0]-p_dir[0]*80, p_from[1]-p_dir[1]*80)
    b=(p_from[0]+p_dir[0]*80, p_from[1]+p_dir[1]*80)
    inter=INSET.boundary.intersection(LineString([a,b]))
    pts=[]
    for g in getattr(inter,'geoms',[inter]):
        if g.geom_type=='Point': pts.append((g.x,g.y))
        elif g.geom_type=='LineString': pts+=list(g.coords)
    if not pts: return p_from
    # choose boundary point closest to the design endpoint, on the outward side
    out=[q for q in pts if (q[0]-p_from[0])*p_dir[0]+(q[1]-p_from[1])*p_dir[1] > -0.5]
    cand=out or pts
    return min(cand,key=lambda q:(q[0]-p_from[0])**2+(q[1]-p_from[1])**2)
def W(path,t,ends=None):
    # path in DESIGN frame; clip facade ends in design frame; then rotate to real
    n=len(path); ends=ends or ['J']*n
    dp=[tuple(p) for p in path]
    if ends[0]=='F':
        v=(dp[0][0]-dp[1][0],dp[0][1]-dp[1][1]); L=math.hypot(*v)
        dp[0]=clip_facade(dp[0],(v[0]/L,v[1]/L))
    if ends[-1]=='F':
        v=(dp[-1][0]-dp[-2][0],dp[-1][1]-dp[-2][1]); L=math.hypot(*v)
        dp[-1]=clip_facade(dp[-1],(v[0]/L,v[1]/L))
    walls.append(([rot(p) for p in dp],t))
def L(pt,typ,u=None): labels.append((rot(pt),typ,u))
def D(pt,w,k): doors.append((rot(pt),w,k))
def RW(path,t): walls.append((path,t))   # real-space core walls
def RD(pt,w,k): doors.append((pt,w,k))

# core walls in REAL space (along actual core edges)
RW([(11.19,9.25),(12.47,9.31),(12.82,9.56)],TU)
RW([(10.37,10.0),(10.24,10.64),(10.28,11.04),(10.35,11.28),(10.91,11.91)],TU)
RW([(10.91,11.91),(11.18,12.04),(11.59,12.16),(12.12,12.14),(12.13,12.12),(13.2,12.7)],TU)
RW([(13.15,10.24),(14.05,10.74)],TU)
RW([(0.6,29.08),(0.96,29.37),(1.32,29.5),(1.63,29.56),(2.42,29.62),(4.94,29.51),(4.93,29.63),(7.11,29.8)],TU)
RW([(1.58,27.1),(2.54,27.17),(5.15,27.4),(6.42,27.36),(6.4,27.21),(6.54,25.48)],TU)
RW([(6.54,25.48),(7.48,25.57)],TU)
RW([(7.48,25.57),(7.34,27.3),(7.31,27.3),(7.11,29.8)],TU)
RW([(28.87,6.53),(28.66,10.75),(28.61,10.76),(28.04,10.73)],TU)
RW([(28.87,6.53),(30.98,6.62)],TU)
RW([(30.98,6.62),(30.7,12.31),(30.69,12.44)],TU)
RW([(30.69,12.44),(27.95,12.31)],TU)
RW([(28.04,10.73),(28.03,10.76),(27.95,12.31)],TU)

# ================= DESIGN-FRAME layout =================
# ---- boundary / corridor walls ----
W([(2.0,19.6),(14.0,19.6)],TU,['F','F'])          # u0/u2
W([(2.0,12.2),(12.2,12.2)],TU,['F','J'])          # u0 / bend corridor
W([(2.0,11.0),(11.2,11.0)],TU,['F','J'])          # u1 / bend corridor
W([(11.2,1.0),(11.2,11.0)],TU,['F','J'])          # stub left (u1)
W([(12.6,1.0),(12.6,9.5)],TU,['F','J'])           # stub right (u3)
W([(22.0,1.0),(22.0,9.5)],TU,['F','J'])           # u3/u4
W([(30.6,1.9),(30.6,11.3)],TU,['F','J'])          # u4/u6 right of core C (lower)
W([(30.6,6.0),(39.5,6.0)],TU,['J','F'])           # u4/u6 horizontal right
W([(8.34,25.8),(14.0,25.8)],TU,['J','F'])         # u2/loggia
W([(2.0,27.7),(6.13,27.7)],TU,['F','J'])          # u2 step top (core B)
W([(6.13,25.8),(6.13,27.7)],TU,['J','J'])         # u2 step right
W([(8.24,30.07),(14.0,30.07)],TU,['J','F'])       # u5/loggia top
W([(27.9,11.3),(30.6,11.3)],TU,['J','J'])         # u6 D bottom (core C top)

# ---- UNIT 0  (x2.8-13, y12.2-19.6) ----
W([(6.5,12.2),(6.5,19.6)],TI,['J','J'])
W([(2.0,15.5),(6.5,15.5)],TI,['F','J'])
W([(6.5,13.1),(12.34,13.1)],TI,['J','J'])
W([(9.46,13.1),(9.46,16.5)],TI,['J','J'])
W([(12.34,13.1),(12.34,16.5)],TI,['J','J'])
W([(6.5,16.5),(14.0,16.5)],TI,['J','F'])
L((4.4,13.8),'bedroom',0); L((4.4,17.6),'bedroom',0)
L((10.0,18.0),'living',0); L((8.0,14.8),'kitchen',0)
L((10.9,14.8),'bathroom',0); L((7.5,12.6),'corridor',0)
D((7.2,12.2),1.0,'entrance'); D((6.5,12.6),0.85,'room')
D((6.5,17.5),0.85,'room'); D((8.0,13.1),0.85,'room')
D((10.9,13.1),0.85,'room'); D((12.7,16.5),0.85,'room')

# ---- UNIT 2 (x2.8-13, y19.6-27.7) ----
W([(5.56,19.6),(5.56,27.7)],TI,['J','J'])
W([(9.44,19.6),(9.44,25.8)],TI,['J','J'])
W([(2.0,22.54),(5.56,22.54)],TI,['F','J'])
W([(5.56,23.94),(7.56,23.94)],TI,['J','J'])
W([(7.56,19.6),(7.56,23.94)],TI,['J','J'])
W([(5.56,21.94),(7.56,21.94)],TI,['J','J'])
W([(9.44,23.5),(14.0,23.5)],TI,['J','F'])
L((3.8,24.8),'living',2); L((3.8,21.0),'bedroom',2)
L((11.2,21.3),'bedroom',2); L((11.2,24.6),'kitchen',2)
L((6.5,22.9),'bathroom',2); L((6.5,20.7),'storeroom',2)
L((8.5,24.7),'corridor',2)
RD((7.0,25.53),1.0,'entrance'); D((5.56,24.7),0.85,'room')
D((3.5,22.54),0.85,'room'); D((9.44,21.5),0.85,'room')
D((9.44,24.6),0.85,'room'); D((7.56,22.9),0.85,'room')
D((7.56,20.7),0.85,'room'); D((10.0,25.8),0.9,'room')

# ---- UNIT 1 (bend) ----
W([(5.5,2.0),(5.5,11.0)],TI,['F','J'])
W([(5.5,6.7),(11.2,6.7)],TI,['J','J'])
W([(7.8,2.0),(7.8,8.2)],TI,['F','J'])
W([(8.8,2.0),(8.8,8.2)],TI,['F','J'])
W([(5.5,8.2),(11.2,8.2)],TI,['J','J'])
W([(5.5,9.3),(10.2,9.3)],TI,['J','J'])
L((4.0,8.0),'living',1); L((6.6,4.5),'bedroom',1)
L((10.0,4.5),'bedroom',1); L((6.6,7.4),'kitchen',1)
L((10.0,7.4),'bathroom',1); L((8.3,8.7),'corridor',1)
D((11.2,8.7),1.0,'entrance'); D((7.8,4.5),0.85,'room')
D((8.8,4.5),0.85,'room'); D((6.6,8.2),0.85,'room')
D((10.0,8.2),0.85,'room'); D((8.3,9.3),0.85,'room')

# ---- UNIT 3 (x12.6-22, y0.3-9.5) ----
W([(16.06,0.3),(16.06,5.66)],TI,['F','J'])
W([(19.0,0.3),(19.0,9.5)],TI,['F','J'])
W([(12.6,5.66),(19.0,5.66)],TI,['J','J'])
W([(14.94,5.66),(14.94,7.88)],TI,['J','J'])
W([(16.56,5.66),(16.56,7.88)],TI,['J','J'])
W([(12.6,7.88),(14.94,7.88)],TI,['J','J'])
W([(16.56,7.88),(19.0,7.88)],TI,['J','J'])
W([(19.0,6.66),(22.0,6.66)],0.0,['J','J'])
L((14.3,3.0),'bedroom',3); L((17.5,3.0),'bedroom',3)
L((20.5,3.5),'living',3); L((13.7,6.7),'kitchen',3)
L((18.0,6.7),'bathroom',3); L((15.75,8.7),'corridor',3)
L((20.5,8.0),'kitchen',3)
D((16.0,9.5),1.0,'entrance'); D((15.5,5.66),0.85,'room')
D((19.0,3.0),0.85,'room'); D((13.7,7.88),0.85,'room')
D((18.0,7.88),0.85,'room'); D((19.0,8.5),0.85,'room')

# ---- UNIT 4 (x22-30.6 wrap core C + right-bottom) ----
W([(22.0,5.46),(28.5,5.46)],TI,['J','J'])
W([(22.0,7.66),(28.5,7.66)],TI,['J','J'])
W([(28.5,4.84),(30.6,4.84)],TI,['J','J'])
W([(35.0,1.9),(35.0,6.0)],TI,['F','J'])
L((25.0,3.0),'bedroom',4); L((37.0,4.0),'bedroom',4)
L((32.5,4.0),'living',4); L((29.5,3.0),'kitchen',4)
L((25.0,8.5),'bathroom',4); L((25.0,6.5),'corridor',4)
RD((28.72,7.0),1.0,'entrance'); D((25.0,5.46),0.85,'room')
D((25.0,7.66),0.85,'room'); D((29.5,4.84),0.85,'room')
RD((30.6,4.0),0.85,'room'); D((35.0,4.0),0.85,'room')

# ---- UNIT 6 (x30.6-38.8 y6-14.1 + D) ----
W([(33.06,6.0),(33.06,11.3)],TI,['J','J'])
W([(33.06,9.0),(35.46,9.0)],TI,['J','J'])
W([(35.46,6.0),(35.46,10.5)],TI,['J','J'])
W([(33.06,10.5),(39.5,10.5)],TI,['J','F'])
W([(30.6,11.3),(33.06,11.3)],TI,['J','J'])
L((32.0,8.5),'corridor',6); L((34.2,7.5),'bathroom',6)
L((34.2,9.8),'kitchen',6); L((37.2,8.0),'bedroom',6)
L((36.5,12.5),'living',6); L((30.0,12.7),'bedroom',6)
RD((30.6,9.5),1.0,'entrance'); D((33.06,7.5),0.85,'room')
D((33.06,9.8),0.85,'room'); D((37.0,10.5),0.85,'room')
D((33.06,11.0),0.85,'room'); D((32.0,11.3),0.85,'room')

# ---- UNIT 5 (top-left x1.4-13.3 y30.07-37.7) 4.5R ----
W([(3.44,30.07),(3.44,37.7)],TI,['J','F'])
W([(3.44,33.0),(14.0,33.0)],TI,['J','F'])
W([(6.14,33.0),(6.14,37.7)],TI,['F','F'])
W([(8.84,33.0),(8.84,37.7)],TI,['F','F'])
W([(3.44,31.74),(14.0,31.74)],TI,['J','F'])
W([(6.06,30.07),(6.06,31.74)],TI,['J','J'])
W([(8.36,30.07),(8.36,31.74)],TI,['J','J'])
W([(10.06,30.07),(10.06,31.74)],TI,['J','J'])
L((2.2,33.5),'living',5); L((4.8,35.3),'bedroom',5)
L((7.5,35.3),'bedroom',5); L((10.5,35.3),'bedroom',5)
L((4.7,30.9),'kitchen',5); L((7.2,30.9),'bathroom',5)
L((9.2,30.9),'bathroom',5); L((11.0,30.9),'storeroom',5)
L((7.5,32.4),'corridor',5)
RD((2.5,29.4),1.0,'entrance'); D((3.44,32.4),0.85,'room')
D((4.8,33.0),0.85,'room'); D((7.5,33.0),0.85,'room')
D((10.5,33.0),0.85,'room'); D((4.7,31.74),0.85,'room')
D((7.2,31.74),0.85,'room'); D((9.2,31.74),0.85,'room')
D((11.0,31.74),0.85,'room')

# ---- public ----
L((6.0,11.6),'corridor'); L((11.9,5.5),'corridor')
L((10.5,28.0),'balcony',2)

def r2(p): return [round(p[0],2),round(p[1],2)]
layout={"facade":FAC,
 "walls":[{"path":[r2(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[({"at":r2(p),"type":t} if u is None else {"at":r2(p),"type":t,"unit":u}) for p,t,u in labels],
 "doors":[{"at":r2(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(layout,open('/home/agent/work/layout.json','w'))
print('walls',len(walls),'labels',len(labels),'doors',len(doors))
