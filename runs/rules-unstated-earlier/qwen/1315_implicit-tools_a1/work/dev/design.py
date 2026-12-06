import json
from geom import OUT, CORES, inner

FAC = 0.25
W, L, D = [], [], []
def wall(pts, t=0.1):
    W.append({'path': [[round(x,2), round(y,2)] for x,y in pts], 'thickness': t})
def hw(y, x0, x1, t=0.1): wall([(x0,y),(x1,y)], t)
def vw(x, y0, y1, t=0.1): wall([(x,y0),(x,y1)], t)
def lab(x,y,t,u=None):
    d={'at':[round(x,2),round(y,2)],'type':t}
    if u is not None: d['unit']=u
    L.append(d)
def door(x,y,w=0.9,k='room'): D.append({'at':[round(x,2),round(y,2)],'width':w,'kind':k})
def core_ring(ci,t=0.15):
    ring = CORES[ci].buffer(t/2, join_style=2)
    W.append({'path':[[round(x,2),round(y,2)] for x,y in list(ring.exterior.coords)[:-1]],'thickness':t})

core_ring(0); core_ring(1); core_ring(2)

# ---- global demising ----
vw(12.6, -1, 9.3, 0.15)          # left unit0 | right unit4
hw(10.6, -1, 10.2, 0.15)         # unit0 | unit1 (west part)
vw(10.2, 9.3, 10.6, 0.15)
hw(19.5, -1, 13.6, 0.15)         # unit1 | unit5
hw(25.5, -1, 6.4, 0.15)          # unit5 | stairB west
hw(25.5, 7.5, 13.6, 0.15)
hw(27.2, -1, 6.4, 0.15)
hw(29.0, 7.5, 13.6, 0.15)        # unit5 east strip | unit3

# ---- unit 0 (y<10.6) ----
vw(5.2, -1, 10.6)
vw(7.0, -1, 9.3)
hw(6.0, -1, 5.2)
hw(4.0, 5.2, 7.0)
hw(7.0, 5.2, 7.0)
hw(6.0, 7.0, 12.6)
vw(10.2, 6.0, 9.3)
hw(7.5, 10.2, 12.6)
hw(9.3, 7.0, 10.2, 0.0)
lab(3.6,4.0,'bedroom',0); lab(3.6,8.3,'bedroom',0)
lab(6.1,3.0,'storeroom',0); lab(6.1,5.5,'corridor',0); lab(6.1,8.2,'bathroom',0)
lab(9.5,4.0,'living',0); lab(8.6,7.7,'kitchen',0); lab(11.4,8.4,'corridor',0)
door(11.6,9.3,0.95,'entrance')
door(5.2,5.0,0.8); door(5.2,6.5,0.8); door(6.1,7.0,0.7); door(6.1,4.0,0.7)
door(7.0,5.5,0.9); door(7.0,6.5,0.9); door(10.2,8.4,0.9)

# ---- unit 1 (10.6-19.5) ----
vw(5.0, 10.6, 19.5)
hw(15.0, -1, 5.0)
hw(13.0, 5.0, 13.6)
vw(8.0, 13.0, 19.5)
hw(16.5, 5.0, 13.6)
hw(15.0, 5.0, 8.0, 0.0)
lab(3.2,12.8,'bedroom',1); lab(3.2,17.2,'bedroom',1)
lab(6.5,11.8,'corridor',1); lab(6.5,14.0,'bathroom',1); lab(6.5,18.0,'kitchen',1)
lab(10.5,14.7,'living',1); lab(10.5,18.0,'storeroom',1)
door(10.3,11.0,0.95,'entrance')
door(5.0,12.0,0.8); door(5.0,17.5,0.8); door(6.5,13.0,0.7); door(6.5,16.5,0.8)
door(8.0,14.5,0.9); door(8.0,18.0,0.7)

# ---- unit 5 (19.5-25.5 + strips) ----
vw(5.0, 19.5, 25.5)
hw(22.5, -1, 5.0)
hw(22.5, 5.0, 13.6)
vw(8.5, 22.5, 29.0)
hw(24.0, 5.0, 8.5)
hw(22.5, 5.0, 8.5, 0.0)
lab(3.2,21.0,'bedroom',5); lab(3.2,24.0,'bedroom',5)
lab(6.7,21.0,'corridor',5); lab(6.7,23.2,'bathroom',5); lab(6.7,24.8,'kitchen',5)
lab(10.8,21.0,'living',5); lab(10.8,24.0,'bedroom',5); lab(10.0,27.2,'storeroom',5)
door(7.45,28.0,0.95,'entrance')
door(5.0,21.0,0.8); door(5.0,24.5,0.8); door(6.7,22.5,0.7); door(6.7,24.0,0.8)
door(8.5,21.0,0.9); door(8.5,24.0,0.8); door(8.5,27.0,0.7)

# ---- unit 3 (29.0-37.8) ----
vw(5.5, 29.0, 39)
hw(33.0, -1, 5.5)
hw(33.0, 5.5, 13.6)
vw(8.5, 33.0, 39)
hw(35.5, 5.5, 8.5)
hw(31.0, 5.5, 13.6)
vw(8.5, 29.0, 31.0)
lab(3.4,31.0,'bedroom',3); lab(3.4,35.5,'bedroom',3)
lab(7.0,30.0,'corridor',3); lab(7.0,32.0,'bathroom',3); lab(7.0,34.2,'kitchen',3); lab(7.0,36.7,'storeroom',3)
lab(10.5,30.0,'living',3); lab(10.5,35.5,'bedroom',3)
door(5.6,29.7,0.95,'entrance')
door(5.5,31.5,0.8); door(5.5,35.0,0.8); door(7.0,31.0,0.7); door(7.0,33.0,0.8); door(7.0,35.5,0.7)
door(8.5,30.0,0.9); door(8.5,35.0,0.8)

# ---- right wing ----
X4 = 21.2; Y6 = 4.6
hw(9.05, X4, 28.66, 0.15)        # corridor bottom
vw(X4, 9.05, 10.4, 0.15)         # corridor west end / unit4 entry
vw(X4, -1, 9.05, 0.15)           # unit4 | unit6
hw(Y6, 31.0, 39.2, 0.15)         # unit6 | unit2 east
hw(12.6, 27.6, 31.0, 0.15)       # north corridor bottom

# unit 4
vw(16.5, -1, 10.4)
hw(5.5, 12.6, 16.5)
hw(5.5, 16.5, X4)
vw(19.0, 5.5, 10.4)
hw(7.5, 16.5, 19.0)
lab(14.5,3.5,'bedroom',4); lab(14.5,7.5,'bedroom',4)
lab(17.7,3.5,'living',4); lab(17.7,6.5,'corridor',4); lab(17.7,8.3,'bathroom',4)
lab(20.1,7.3,'kitchen',4); lab(20.1,3.5,'storeroom',4)
door(X4,9.6,0.95,'entrance')
door(16.5,3.5,0.8); door(16.5,7.0,0.8); door(17.7,5.5,0.9); door(17.7,7.5,0.7)
door(19.0,6.5,0.8); door(19.0,3.5,0.7)

# unit 6
vw(24.5, -1, 9.05)
hw(5.5, 24.5, 28.66)
vw(26.5, 5.5, 9.05)
hw(7.5, 24.5, 26.5)
hw(5.5, 28.66, 31.0)
lab(22.8,3.5,'bedroom',6); lab(22.8,7.3,'bedroom',6)
lab(25.5,3.5,'living',6); lab(25.5,6.5,'corridor',6); lab(25.5,8.3,'bathroom',6)
lab(27.6,7.3,'kitchen',6); lab(29.8,4.0,'storeroom',6); lab(35.0,4.0,'bedroom',6)
door(25.0,9.05,0.95,'entrance')
door(24.5,3.5,0.8); door(24.5,7.0,0.8); door(25.5,5.5,0.9); door(25.5,7.5,0.7)
door(26.5,6.5,0.8); door(28.66,4.0,0.7); door(33.0,5.5,0.8)

# unit 2
vw(34.5, Y6, 15.5)
hw(9.5, 31.0, 34.5)
hw(12.6, 31.0, 34.5)
hw(9.5, 34.5, 39.2)
hw(12.6, 34.5, 39.2)
lab(32.7,7.0,'bedroom',2); lab(32.7,11.0,'corridor',2); lab(32.7,14.0,'bathroom',2)
lab(36.5,7.0,'living',2); lab(36.5,11.0,'kitchen',2); lab(36.5,14.0,'bedroom',2)
lab(29.3,14.0,'storeroom',2)
door(31.0,13.2,0.95,'entrance')
door(34.5,7.0,0.8); door(34.5,11.0,0.8); door(34.5,14.0,0.8); door(32.7,9.5,0.8); door(32.7,12.6,0.7)

lab(29.3,13.2,'corridor'); door(29.3,12.44,0.95,'entrance')
lab(25.0,9.65,'corridor'); door(28.66,9.6,0.95,'entrance')

json.dump({'facade':FAC,'walls':W,'labels':L,'doors':D}, open('/home/agent/work/layout.json','w'), indent=1)
print('walls',len(W),'labels',len(L),'doors',len(D))
