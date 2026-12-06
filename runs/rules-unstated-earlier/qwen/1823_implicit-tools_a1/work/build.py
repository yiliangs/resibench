import json, math
from shapely.geometry import Polygon, LineString, Point

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
FAC = 0.3
TH = math.atan2(2.47, 40.76)
C, S = math.cos(TH), math.sin(TH)
def to_orig(p):
    u, v = p
    return [round(u*C - v*S, 2), round(u*S + v*C, 2)]

uL, uR = 3.19, 20.17
vB, vT = 0.13, 45.6
v1, v2 = 10.783, 15.352
v3, v4 = 30.429, 35.018
coreU = 14.64
# corridor faces (tuned to hit net areas)
EB, ET = 13.91, 13.80     # east-unit west face, bottom / top
D, CC = 13.53, 9.82       # middle band east / west face
A, B = 10.70, 11.16       # west-unit east face, bottom / hall band

walls, labels, doors = [], [], []
def W(p,t): walls.append((p,t))
def L(at,ty,un=None): labels.append((at,ty,un))
def D_(at,w,k): doors.append((at,w,k))

# corridor
W([(A,-0.2),(A,v1),(B,v1),(B,v2),(CC,v2),(CC,v3),(B,v3),(B,v4),(A,v4),(A,46.2)],0.2)
W([(EB,-0.2),(EB,v1),(coreU,v1)],0.2)
W([(coreU,v2),(D,v2),(D,v3),(coreU,v3)],0.2)
W([(coreU,v4),(ET,v4),(ET,46.2)],0.2)
W([(coreU,v1),(20.6,v1)],0.2)
W([(coreU,v2),(20.6,v2)],0.2)
W([(coreU,v3),(20.6,v3)],0.2)
W([(coreU,v4),(20.6,v4)],0.2)
W([(2.8,v2),(B,v2)],0.2)
W([(2.8,v3),(B,v3)],0.2)
L((11.7,22.9),'corridor')

# E1 unit0
W([(EB,4.10),(20.6,4.10)],0.1)
W([(EB+2.0,4.10),(EB+2.0,v1)],0.1)
W([(EB,8.5),(EB+2.0,8.5)],0.1)
W([(EB+2.8,8.5),(20.6,8.5)],0.1)
W([(EB+2.8,8.5),(EB+2.8,v1)],0.1)
L((17,2.2),'living',0); L((EB+1.0,6.3),'corridor',0); L((EB+1.0,9.6),'bathroom',0)
L((18,6.3),'bedroom',0); L((18.4,9.6),'kitchen',0)
D_((EB,6.3),1.0,'entrance'); D_((EB+1.0,4.10),0.9,'room'); D_((EB+2.0,6.3),0.9,'room')
D_((EB+1.0,8.5),0.8,'room'); D_((EB+2.8,9.6),0.9,'room')

# E3 unit3
W([(ET,41.45),(20.6,41.45)],0.1)
W([(ET+2.0,v4),(ET+2.0,41.45)],0.1)
W([(ET,37.23),(ET+2.0,37.23)],0.1)
W([(ET+2.8,37.23),(20.6,37.23)],0.1)
W([(ET+2.8,v4),(ET+2.8,37.23)],0.1)
L((17,43.5),'living',3); L((ET+1.0,39.3),'corridor',3); L((ET+1.0,36.1),'bathroom',3)
L((18,39.3),'bedroom',3); L((18.4,36.1),'kitchen',3)
D_((ET,39.3),1.0,'entrance'); D_((ET+1.0,41.45),0.9,'room'); D_((ET+2.0,39.3),0.9,'room')
D_((ET+1.0,37.23),0.8,'room'); D_((ET+2.8,36.1),0.9,'room')

# E2 unit1
sp = D+2.03
e2_w = [([(sp,v2),(sp,v3)],0.1),
 ([(D,17.4),(sp,17.4)],0.1),([(D,20.4),(sp,20.4)],0.1),
 ([(D,23.6),(sp,23.6)],0.1),([(D,27.0),(sp,27.0)],0.1),
 ([(sp,19.7),(20.6,19.7)],0.1),([(sp,26.3),(20.6,26.3)],0.1)]
e2_l = [((D+1.0,22.0),'corridor',1),((17.9,23.0),'living',1),((17.9,17.5),'bedroom',1),
 ((17.9,28.4),'bedroom',1),((D+1.0,25.3),'kitchen',1),((D+1.0,18.9),'bathroom',1),
 ((D+1.0,16.4),'storeroom',1),((D+1.0,28.7),'bathroom',1)]
e2_d = [((D,22.0),1.0,'entrance'),((sp,22.0),0.9,'room'),((17.9,19.7),0.9,'room'),
 ((17.9,26.3),0.9,'room'),((D+1.0,20.4),0.8,'room'),((D+1.0,23.6),0.8,'room'),
 ((sp,16.4),0.8,'room'),((sp,28.7),0.8,'room')]
for p,t in e2_w: W(p,t)
for at,ty,un in e2_l: L(at,ty,un)
for at,w,k in e2_d: D_(at,w,k)
# W2 unit4 mirror
M2 = D+CC
for p,t in e2_w: W([(M2-u,v) for u,v in p],t)
for at,ty,un in e2_l: L((M2-at[0],at[1]),ty,4)
for at,w,k in e2_d: D_((M2-at[0],at[1]),w,k)

# W1 unit2
w1_w = [([(7.7,-0.2),(7.7,6.0)],0.1),
 ([(7.7,4.1),(A,4.1)],0.1),
 ([(2.8,6.0),(A,6.0)],0.1),
 ([(8.2,8.3),(A,8.3)],0.1),
 ([(6.6,6.0),(6.6,v2)],0.1),
 ([(2.8,v1),(6.6,v1)],0.1),
 ([(8.2,6.0),(8.2,v1)],0.1),
 ([(8.2,v1),(A,v1)],0.1),
 ([(8.2,v1),(8.2,v2)],0.1),
 ([(8.2,13.6),(9.8,13.6)],0.1),
 ([(9.8,13.6),(9.8,v2)],0.1)]
w1_l = [((5.3,3.0),'living',2),((9.2,2.0),'bedroom',2),((9.2,5.0),'kitchen',2),
 ((9.4,7.1),'bathroom',2),((9.4,9.5),'bathroom',2),((7.4,10.0),'corridor',2),
 ((4.8,8.4),'bedroom',2),((4.8,13.0),'bedroom',2),((9.9,12.0),'corridor',2),
 ((9.0,14.5),'storeroom',2)]
w1_d = [((B,12.0),1.0,'entrance'),((8.2,12.0),0.9,'room'),((7.4,6.0),0.9,'room'),
 ((6.6,8.4),0.9,'room'),((6.6,13.0),0.9,'room'),((8.2,7.2),0.8,'room'),
 ((8.2,9.5),0.8,'room'),((7.7,5.0),0.8,'room'),((7.7,2.0),0.9,'room'),((9.0,13.6),0.7,'room')]
for p,t in w1_w: W(p,t)
for at,ty,un in w1_l: L(at,ty,un)
for at,w,k in w1_d: D_(at,w,k)
# W3 unit5 mirror in v
lo1,hi1,lo3,hi3 = 0.13,15.352,30.429,45.6
sc=(hi3-lo3)/(hi1-lo1)
def mv(v): return hi3-(v-lo1)*sc
for p,t in w1_w: W([(u,mv(v)) for u,v in p],t)
for at,ty,un in w1_l: L((at[0],mv(at[1])),ty,5)
for at,w,k in w1_d: D_((at[0],mv(at[1])),w,k)

out={'facade':FAC,
 'walls':[{'path':[to_orig(p) for p in path],'thickness':t} for path,t in walls if t>0],
 'labels':[{'at':to_orig(at),'type':ty,**({'unit':un} if un is not None else {})} for at,ty,un in labels],
 'doors':[{'at':to_orig(at),'width':w,'kind':k} for at,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
print('wrote',len(out['walls']),'walls',len(out['labels']),'labels',len(out['doors']),'doors')
