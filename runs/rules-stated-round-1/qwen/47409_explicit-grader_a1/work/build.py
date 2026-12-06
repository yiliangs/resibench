import json, math
from frame import to_uv, to_xy, data

F = 0.45          # facade
TB = 0.15         # balcony wall
TD = 0.20         # demising / core
TI = 0.18         # internal

U0 = 26.60        # u-min outline baseline
UB = 40.45        # balcony wall / room u-max centreline
UM = 40.77        # u-max outline baseline

walls = []   # (path_uv, thickness)
labels = []  # (u, v, type, unit)
doors = []   # (u, v, width, kind)

def W(path, t):
    walls.append((path, t))
def L(u, v, ty, unit=None):
    labels.append((u, v, ty, unit))
def D(u, v, w, kind):
    doors.append((u, v, w, kind))

def rect_walls(u0, v0, u1, v1, t, skip=()):
    # skip: 'l','r','b','t'
    if 'l' not in skip: W([(u0,v0),(u0,v1)], t)
    if 'r' not in skip: W([(u1,v0),(u1,v1)], t)
    if 'b' not in skip: W([(u0,v0),(u1,v0)], t)
    if 't' not in skip: W([(u0,v1),(u1,v1)], t)

# ---------------- cores ----------------
# core1 (stair1) v -11.44..-8.91
W([(32.14,-11.44),(32.14,-8.91)], TD)
W([(32.14,-11.44),(40.45,-11.44)], TD)
W([(26.20,-8.86),(40.45,-8.86)], TD)
# core2 v 6.39..8.89
W([(32.29,6.39),(32.29,8.89)], TD)
W([(26.20,6.39),(39.45,6.39)], TD)
W([(26.20,8.94),(40.45,8.94)], TD)
# core3 v 24.20..26.72
W([(32.16,24.20),(32.16,26.72)], TD)
W([(26.20,24.20),(39.48,24.20)], TD)
W([(32.16,26.72),(40.45,26.72)], TD)
# demising
W([(26.20,-0.21),(40.45,-0.21)], TD)
W([(26.20,15.51),(40.45,15.51)], TD)
# balcony walls
W([(40.45,-19.20),(40.45,-11.50)], TB)   # unit0 end balcony
W([(40.45,-8.70),(40.45,-0.05)], TB)     # unit2 mid balcony
W([(40.45,15.35),(40.45,23.95)], TB)     # unit3 mid balcony
W([(40.45,26.72),(40.45,34.50)], TB)     # unit1 end balcony

ENT = 35.0

i0 = (len(walls), len(labels), len(doors))
# ---------------- unit0 : S0 end L-shape (3.5 rooms) ----------------
# local t measured from entrance edge v=-11.44 downward; v = -11.44 - t
def u0v(t): return -11.44 - t
# main u 26.60..40.45, t 0..7.94 ; strip u 26.60..32.14, t -2.53..0
W([(30.60,u0v(0)),(30.60,u0v(5.00))], TI)          # u-min row | living
W([(26.20,u0v(4.00)),(30.60,u0v(4.00))], TI)       # bed1|bed2
W([(30.60,u0v(5.00)),(40.45,u0v(5.00))], TI)       # living | far band
W([(33.60,u0v(5.00)),(33.60,u0v(7.94))], TI)       # bed2ext | kitchen
W([(36.80,u0v(5.00)),(36.80,u0v(7.94))], TI)       # kitchen | bath2
W([(26.20,u0v(0)),(32.14,u0v(0))], TI)             # strip | main
W([(29.40,u0v(0)),(29.40,u0v(-2.53))], TI)         # storage | bath1
L(36.0,u0v(2.5),'living',0)
L(28.6,u0v(2.0),'bedroom',0)
L(28.6,u0v(6.0),'bedroom',0)
L(35.2,u0v(6.5),'kitchen',0)
L(38.6,u0v(6.5),'bathroom',0)
L(31.0,u0v(-1.2),'bathroom',0)
L(28.0,u0v(-1.2),'storeroom',0)
L(41.5,u0v(4.0),'balcony',0)
D(ENT,-11.44,1.0,'entrance')
D(30.60,u0v(2.0),0.8,'room')
D(30.60,u0v(4.5),0.8,'room')
D(31.40,u0v(0),0.8,'room')
D(29.40,u0v(-1.2),0.8,'room')
D(35.20,u0v(5.0),0.8,'room')
D(38.60,u0v(5.0),0.8,'room')
D(40.45,u0v(2.5),1.2,'room')

# ---------------- unit2 : S1 lower rect (5.5 rooms) ----------------
i2 = (len(walls), len(labels), len(doors))
# v -8.91..-0.21, entrance bottom
W([(31.10,-8.86),(31.10,-0.21)], TI)
W([(26.20,-6.01),(31.10,-6.01)], TI)
W([(26.20,-3.11),(31.10,-3.11)], TI)
W([(32.30,-4.60),(40.45,-4.60)], TI)
W([(32.30,-4.60),(32.30,-0.21)], 0.0)
W([(34.20,-4.60),(34.20,-0.21)], TI)
W([(36.00,-4.60),(36.00,-0.21)], TI)
W([(34.20,-2.40),(36.00,-2.40)], TI)
L(36.0,-6.5,'living',2)
L(28.8,-7.5,'bedroom',2)
L(28.8,-4.5,'bedroom',2)
L(28.8,-1.6,'bedroom',2)
L(38.2,-2.4,'bedroom',2)
L(33.2,-2.4,'kitchen',2)
L(35.1,-3.5,'bathroom',2)
L(35.1,-1.3,'bathroom',2)
L(41.5,-4.5,'balcony',2)
D(ENT,-8.86,1.0,'entrance')
D(31.10,-7.5,0.8,'room')
D(31.10,-3.9,0.8,'room')
D(31.10,-1.6,0.8,'room')
D(38.0,-4.60,0.8,'room')
D(35.1,-4.60,0.8,'room')
D(35.1,-2.40,0.8,'room')
D(40.45,-6.5,1.2,'room')

# ---------------- unit3 : mirror of unit2, S2 upper ----------------
def m3(v): return 15.29 - v
for (path,t) in walls[i2[0]:]:
    W([(u,m3(v)) for (u,v) in path], t)
for (u,v,ty,un) in labels[i2[1]:]:
    L(u,m3(v),ty,3)
for (u,v,w,k) in doors[i2[2]:]:
    D(u,m3(v),w,k)

# ---------------- unit1 : mirror of unit0, S3 end ----------------
def m1(v): return 15.28 - v
for (path,t) in walls[i0[0]:i2[0]]:
    W([(u,m1(v)) for (u,v) in path], t)
for (u,v,ty,un) in labels[i0[1]:i2[1]]:
    L(u,m1(v),ty,1)
for (u,v,w,k) in doors[i0[2]:i2[2]]:
    D(u,m1(v),w,k)

# ---------------- unit4 : S1 upper small rect ----------------
i4 = (len(walls), len(labels), len(doors))
# v -0.21..6.39 entrance top 6.39
W([(30.60,-0.21),(30.60,6.39)], TI)
W([(26.20,1.60),(30.60,1.60)], TI)
W([(30.60,2.40),(40.45,2.40)], TI)
W([(33.00,-0.21),(33.00,2.40)], TI)
W([(35.00,-0.21),(35.00,2.40)], TI)
L(36.0,4.4,'living',4)
L(28.6,4.0,'bedroom',4)
L(28.6,0.7,'storeroom',4)
L(37.7,1.1,'bedroom',4)
L(31.8,1.1,'kitchen',4)
L(34.0,1.1,'bathroom',4)
D(ENT,6.39,1.0,'entrance')
D(30.60,4.0,0.8,'room')
D(28.6,1.60,0.8,'room')
D(37.7,2.40,0.8,'room')
D(31.8,2.40,0.8,'room')
D(34.0,2.40,0.8,'room')

# ---------------- unit5 : mirror of unit4, S2 lower ----------------
def m5(v): return 15.28 - v
for (path,t) in walls[i4[0]:]:
    W([(u,(8.94 if abs(m5(v)-8.89)<0.001 else m5(v))) for (u,v) in path], t)
for (u,v,ty,un) in labels[i4[1]:]:
    L(u,m5(v),ty,5)
for (u,v,w,k) in doors[i4[2]:]:
    vv=m5(v)
    if abs(vv-8.89)<0.001: vv=8.94
    D(u,vv,w,k)

# ---------------- emit ----------------
def r2(p):
    x,y = to_xy(p)
    return [round(x,2), round(y,2)]

out = {
  'facade': F,
  'walls': [{'path':[r2(p) for p in path], 'thickness':t} for (path,t) in walls],
  'labels': [{'at':r2((u,v)), 'type':ty, **({'unit':un} if un is not None else {})} for (u,v,ty,un) in labels],
  'doors': [{'at':r2((u,v)), 'width':w, 'kind':k} for (u,v,w,k) in doors],
}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)
print('walls',len(walls),'labels',len(labels),'doors',len(doors))
