import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import numpy as np
from geom import to_xy, to_ab, outline, cores, DATA
import engine

FACADE = 0.3
walls, labels, doors = [], [], []
def W(path_ab, t):
    walls.append({'path': [to_xy(a, b) for a, b in path_ab], 'thickness': t})
def L(a, b, typ, unit=None):
    d = {'at': to_xy(a, b), 'type': typ}
    if unit is not None: d['unit'] = unit
    labels.append(d)
def D(a, b, width, kind):
    doors.append({'at': to_xy(a, b), 'width': width, 'kind': kind})

for t, g in cores:
    th = 0.12 if t == 'staircase' else 0.10
    ring = g.buffer(th/2, join_style=2).exterior.coords
    walls.append({'path': [[round(x,4), round(y,4)] for x, y in ring], 'thickness': th})

FW, FE = 0.2, 13.92
BW, BE = 6.09, 7.6
DEM, INT = 0.15, 0.08
A4 = 29.0      # middle | unit4 boundary
A36 = 17.3     # unit3 | unit6
A05 = 24.2     # unit0 | unit5
WR = -1.2

# demising walls
W([(6.9, -1.2), (6.9, 14.1)], DEM)
W([(A36, -1.2), (A36, BW)], DEM)
W([(A4, -1.2), (A4, 14.1)], DEM)
W([(15.2, BE), (15.2, FE)], DEM)
W([(18.94, BE), (18.94, FE)], DEM)
W([(A05, BE), (A05, FE)], DEM)
W([(6.9, BW), (9.58, BW)], 0.12)
W([(26.01, BW), (A4, BW)], 0.12)
W([(6.9, BE), (9.58, BE)], 0.12)
W([(26.01, BE), (A4, BE)], 0.12)
L(8.3, 6.9, 'corridor')
L(28.0, 6.9, 'corridor')

rooms, open_pairs = {}, {}
def set_rooms(u, rl, opens=()):
    rooms[u] = rl; open_pairs[u] = set(frozenset(p) for p in opens)
def gen_internal(u):
    rl = rooms[u]; ops = open_pairs.get(u, set()); segs = []; n = len(rl)
    for i in range(n):
        a0,a1,b0,b1,typ = rl[i]
        for j in range(i+1, n):
            c0,c1,d0,d1,_ = rl[j]
            if abs(a1-c0)<1e-6:
                lo,hi=max(b0,d0),min(b1,d1)
                if lo<=0.35: lo=-1.3
                if hi>=13.85: hi=14.05
                if hi-lo>1e-6: segs.append(([(a1,lo),(a1,hi)], 0.0 if frozenset((i,j)) in ops else INT))
            if abs(c1-a0)<1e-6:
                lo,hi=max(b0,d0),min(b1,d1)
                if lo<=0.35: lo=-1.3
                if hi>=13.85: hi=14.05
                if hi-lo>1e-6: segs.append(([(a0,lo),(a0,hi)], 0.0 if frozenset((i,j)) in ops else INT))
            if abs(b1-d0)<1e-6:
                lo,hi=max(a0,c0),min(a1,c1)
                if hi-lo>1e-6: segs.append(([(lo,b1),(hi,b1)], 0.0 if frozenset((i,j)) in ops else INT))
            if abs(d1-b0)<1e-6:
                lo,hi=max(a0,c0),min(a1,c1)
                if hi-lo>1e-6: segs.append(([(lo,b0),(hi,b0)], 0.0 if frozenset((i,j)) in ops else INT))
    for path,t in segs: W(path,t)

def lab(a0,a1,b0,b1,typ,u,la=None,lb=None):
    if la is None: la=(a0+a1)/2
    if lb is None: lb=(b0+b1)/2
    if lb < 0.4: lb = 1.0
    L(la,lb,typ,u)

# UNIT 3 (3.5,65) west a7.0-17.6
set_rooms(3, [
 (6.9,11.3,0.3,4.2,'living'),       #0
 (11.3,14.6,0.3,4.2,'bedroom'),     #1
 (14.6,17.3,0.3,4.2,'bedroom'),     #2
 (9.8,14.8,4.2,5.4,'corridor'),    #3 hall
 (6.9,9.8,4.2,6.09,'kitchen'),     #4
 (14.8,17.6,4.2,6.09,'bathroom'),  #5
 (9.8,14.8,5.4,6.09,'storeroom'),  #6
], opens=[(3,4)])
gen_internal(3)
lab(6.9,11.3,0.3,4.2,'living',3); lab(11.3,14.6,0.3,4.2,'bedroom',3); lab(14.6,17.3,0.3,4.2,'bedroom',3)
lab(9.8,14.8,4.2,5.4,'corridor',3); lab(6.9,9.8,4.2,6.09,'kitchen',3,8.4,5.0)
lab(14.8,17.6,4.2,6.09,'bathroom',3,16.2,5.0); lab(9.8,14.8,5.4,6.09,'storeroom',3,11.0,5.75)
D(8.5,6.09,1.0,'entrance'); D(10.5,4.2,0.8,'room'); D(12.8,4.2,0.8,'room')
D(14.7,4.2,0.8,'room'); D(15.5,4.2,0.8,'room'); D(12.0,5.4,0.8,'room')

# UNIT 6 (3.5,65) west a17.3-29.0
set_rooms(6, [
 (17.3,22.0,0.3,4.2,'living'),
 (22.0,26.0,0.3,4.2,'bedroom'),
 (26.0,29.0,0.3,4.2,'bedroom'),
 (17.3,20.0,4.2,6.09,'kitchen'),
 (20.0,26.8,4.2,6.09,'corridor'),
 (26.8,29.0,4.2,6.09,'bathroom'),
], opens=[(0,4)])
gen_internal(6)
lab(17.3,22.0,0.3,4.2,'living',6); lab(22.0,26.0,0.3,4.2,'bedroom',6); lab(26.0,29.0,0.3,4.2,'bedroom',6)
lab(17.3,20.0,4.2,6.09,'kitchen',6,18.6,5.0); lab(20.0,26.8,4.2,6.09,'corridor',6,24.0,5.0)
lab(26.8,29.0,4.2,6.09,'bathroom',6,27.9,5.0)
D(24.0,6.15,1.0,'entrance'); D(19.0,4.2,0.8,'room'); D(25.0,4.2,0.8,'room')
D(26.4,4.2,0.8,'room'); D(27.5,4.2,0.8,'room')

# UNIT 2 (2.5,45) east a7.0-15.2
set_rooms(2, [
 (6.9,11.4,9.9,FE,'living'),
 (11.4,15.2,9.9,FE,'bedroom'),
 (9.8,12.6,BE,8.8,'corridor'),
 (6.9,9.8,BE,9.9,'kitchen'),
 (12.6,15.2,BE,9.9,'bathroom'),
 (9.8,12.6,8.8,9.9,'storeroom'),
], opens=[(2,3)])
gen_internal(2)
for r in rooms[2]: lab(*r[:4],r[4],2)
D(8.0,7.6,1.0,'entrance'); D(10.5,9.9,0.8,'room'); D(12.5,9.9,0.8,'room')
D(12.6,8.2,0.8,'room'); D(11.0,8.8,0.8,'room')

# UNIT 0 (1.5,27) east a18.94-24.0
set_rooms(0, [
 (18.94,24.2,9.9,FE,'living'),
 (18.94,21.6,BE,9.9,'kitchen'),
 (21.6,24.2,BE,9.9,'bathroom'),
])
gen_internal(0)
lab(18.94,24.2,9.9,FE,'living',0); lab(18.94,21.6,BE,9.9,'kitchen',0,20.0,8.8); lab(21.6,24.2,BE,9.9,'bathroom',0,22.9,8.8)
D(19.6,7.83,1.0,'entrance'); D(19.5,9.9,0.8,'room'); D(22.6,9.9,0.8,'room')

# UNIT 5 (1.5,27) east a24.0-29.0
set_rooms(5, [
 (24.2,29.0,9.9,FE,'living'),
 (24.2,26.4,BE,9.9,'kitchen'),
 (26.4,29.0,BE,9.9,'bathroom'),
])
gen_internal(5)
lab(24.2,29.0,9.9,FE,'living',5); lab(24.2,26.4,BE,9.9,'kitchen',5,25.3,8.8); lab(26.4,29.0,BE,9.9,'bathroom',5,27.7,8.8)
D(25.2,7.68,1.0,'entrance'); D(25.2,9.9,0.8,'room'); D(27.7,9.9,0.8,'room')

# UNIT 1 (4.5,87) a-1.3 to 6.9 full width
set_rooms(1, [
 (-1.3,3.8,WR,5.0,'living'),
 (3.8,6.9,WR,5.0,'bedroom'),
 (-1.3,6.9,5.0,8.5,'corridor'),
 (-1.3,2.8,8.5,14.1,'bedroom'),
 (2.8,5.2,8.5,14.1,'bedroom'),
 (5.2,6.9,8.5,11.0,'bathroom'),
 (5.2,6.9,11.0,14.1,'kitchen'),
])
gen_internal(1)
lab(-1.3,3.8,WR,5.0,'living',1); lab(3.8,6.9,WR,5.0,'bedroom',1)
lab(-1.3,6.9,5.0,8.5,'corridor',1,5.5,7.0); lab(-1.3,2.8,8.5,14.1,'bedroom',1); lab(2.8,5.2,8.5,14.1,'bedroom',1)
lab(5.2,6.9,8.5,11.0,'bathroom',1); lab(5.2,6.9,11.0,14.1,'kitchen',1)
D(6.9,6.7,1.0,'entrance'); D(2.0,5.0,0.8,'room'); D(5.0,5.0,0.8,'room')
D(1.5,8.5,0.8,'room'); D(4.0,8.5,0.8,'room'); D(6.0,8.5,0.8,'room'); D(6.0,11.0,0.8,'room')

# UNIT 4 (4.5,82) a30.2 to 37.0 full width
set_rooms(4, [
 (32.6,37.0,WR,6.0,'living'),
 (29.0,32.6,WR,3.0,'bedroom'),
 (29.0,32.6,3.0,6.0,'bedroom'),
 (29.0,37.0,6.0,7.3,'corridor'),
 (33.4,37.0,7.3,14.1,'bedroom'),
 (29.0,33.4,7.3,10.6,'kitchen'),
 (29.0,33.4,10.6,14.1,'bathroom'),
], opens=[])
gen_internal(4)
for r in rooms[4]: lab(*r[:4],r[4],4)
D(29.0,6.7,1.0,'entrance'); D(34.0,6.0,0.8,'room'); D(31.4,6.0,0.8,'room')
D(31.4,3.0,0.8,'room'); D(35.0,7.3,0.8,'room'); D(30.5,7.3,0.8,'room'); D(31.0,10.6,0.8,'room')

D(9.53,6.9,1.0,'room'); D(26.07,6.9,1.0,'room')

def rnd(o):
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    if isinstance(o,list): return [rnd(v) for v in o]
    if isinstance(o,float): return round(o,2)
    return o
out={'facade':FACADE,'walls':rnd(walls),'labels':rnd(labels),'doors':rnd(doors)}
json.dump(out,open('/home/agent/work/layout.json','w'))
if __name__=='__main__':
    engine.report(out['walls'],out['labels'],FACADE)
