import json, math
from engine import simulate, to_orig, ROUT, RCORES
from shapely.geometry import Polygon, LineString, Point

FAC = 0.3
walls = []; labels = []; doors = []
def W(path, t=0.1): walls.append({'path': [[round(x,2),round(y,2)] for x,y in path], 'thickness': t})
def L(at, typ, unit=None):
    d = {'at': [round(at[0],2), round(at[1],2)], 'type': typ}
    if unit is not None: d['unit'] = unit
    labels.append(d)
def D(at, width=0.9, kind='room'): doors.append({'at':[round(at[0],2),round(at[1],2)],'width':width,'kind':kind})

xL = 14.45; xR = 31.7; xiR = 30.12
yT = 19.79; yB = -13.86
Y0 = 13.45; Y12r = 2.65; Y12l = 4.61; Y3 = -7.3
xc = 21.7; xk = 22.9
LA = 8.06   # landing A bottom
LB = -0.5   # landing B top (extended into unit2 right zone as public circulation)

# ---- demising ----
W([(xL,Y0),(xR,Y0)], 0.2)
W([(xL,Y12l),(xk,Y12l),(xk,Y12r),(xR,Y12r)], 0.2)
W([(xL,Y3),(xR,Y3)], 0.2)

# ---- core A + landing A ----
W([(xk,LA),(xk,8.0)], 0.2)
W([(xk,9.26),(xk,Y0)], 0.2)
W([(xk,LA),(xR,LA)], 0.2)
W([(25.18,9.26),(xR,9.26)], 0.15); D((27.6,9.26),1.0,'room')
W([(xk,9.83),(25.18,9.83)], 0.15); D((24.0,9.83),1.0,'room')
W([(25.18,9.83),(25.18,Y0)], 0.15)
W([(25.18,11.97),(xR,11.97)], 0.15)   # stair A top face wall
L((26.5,8.7),'corridor')

# ---- core B + landing B ----
W([(xk,-3.34),(xk,-2.5)], 0.2)
W([(xk,Y3),(xk,-3.34)], 0.2)
W([(xk,-2.5),(xk,LB)], 0.2)
W([(xk,LB),(xR,LB)], 0.2)
W([(25.15,-3.34),(xR,-3.34)], 0.15); D((27.6,-3.34),1.0,'room')
W([(xk,-3.86),(25.15,-3.86)], 0.15); D((24.0,-3.86),1.0,'room')
W([(25.15,-6.08),(25.15,-3.34)], 0.15)
W([(25.15,-6.08),(xiR,-6.08)], 0.15)   # stair B bottom face wall
W([(xk,-5.58),(24.88,-5.58)], 0.15)    # elev B bottom face wall
L((26.5,-2.7),'corridor')

# ---- corridors C0/C3 ----
W([(xc,LA),(xc,Y0)], 0.15); W([(xc,LA),(xk,LA)], 0.15)
L((22.3,11.0),'corridor'); D((22.3,Y0),1.0,'entrance')
W([(xc,Y3),(xc,-2.5)], 0.15); W([(xc,-2.5),(xk,-2.5)], 0.15)
L((22.3,-5.0),'corridor'); D((22.3,Y3),1.0,'entrance')
D((28.5,LA),1.0,'entrance')   # unit1
D((23.8,LB),1.0,'entrance')   # unit2

# ---- shaft-embedding walls ----
W([(23.14,Y12r),(23.14,LA)], 0.3)     # shafts 9,11 (unit1)
W([(23.5,-5.9),(23.5,-4.8)], 0.2)     # shafts 0,5 enclosure duct (unit2)
W([(23.0,-5.9),(23.5,-5.9)], 0.2)
W([(23.0,-4.8),(23.5,-4.8)], 0.2)
W([(23.04,2.65),(25.13,2.65)], 0.3)   # shaft13 top (on demising Y12r) - thicken
W([(26.72,12.2),(26.72,13.1)], 0.3)   # shaft2 (unit1 above-stair)
W([(29.4,12.34),(xiR,12.34)], 0.2)    # shaft3 enclosure
W([(26.66,-7.2),(26.66,-6.3)], 0.3)   # shaft7 (unit2 wing)
W([(29.35,-6.44),(30.08,-6.44)], 0.2) # shaft4 enclosure

# ================= UNIT 0 =================
W([(xL,16.3),(xR,16.3)], 0.1)
W([(24.0,16.3),(24.0,yT)], 0.1)
W([(19.0,Y0),(19.0,16.3)], 0.1)
W([(22.5,Y0),(22.5,16.3)], 0.1)
W([(25.5,Y0),(25.5,16.3)], 0.1)
W([(28.0,Y0),(28.0,16.3)], 0.1)
L((20.5,18.0),'living',0); L((27.0,18.0),'bedroom',0)
L((16.9,14.8),'bedroom',0); L((20.7,14.8),'corridor',0)
L((24.0,14.8),'kitchen',0); L((26.7,14.8),'bathroom',0); L((29.0,14.8),'storeroom',0)
D((21.0,16.3),0.9); D((24.0,18.0),0.9); D((19.0,14.8),0.8)
D((22.5,14.8),0.9); D((25.5,14.8),0.8); D((28.0,14.8),0.8)

# ================= UNIT 3 =================
W([(xL,-10.4),(xR,-10.4)], 0.1)
W([(24.0,yB),(24.0,-10.4)], 0.1)
W([(19.0,-10.4),(19.0,Y3)], 0.1)
W([(22.5,-10.4),(22.5,Y3)], 0.1)
W([(25.5,-10.4),(25.5,Y3)], 0.1)
W([(28.0,-10.4),(28.0,Y3)], 0.1)
L((20.5,-12.0),'living',3); L((27.0,-12.0),'bedroom',3)
L((16.9,-8.9),'bedroom',3); L((20.7,-8.9),'corridor',3)
L((24.0,-8.9),'kitchen',3); L((26.7,-8.9),'bathroom',3); L((29.0,-8.9),'storeroom',3)
D((21.0,-10.4),0.9); D((24.0,-12.0),0.9); D((19.0,-8.9),0.8)
D((22.5,-8.9),0.9); D((25.5,-8.9),0.8); D((28.0,-8.9),0.8)

# ================= UNIT 1 =================
# left upper bedrooms
W([(xL,10.675),(xc,10.675)], 0.1)
W([(16.7,8.05),(xc,8.05)], 0.1)
# right below landing
W([(22.9,5.5),(xR,5.5)], 0.1)
W([(27.3,Y12r),(27.3,5.5)], 0.1)
W([(27.0,5.5),(27.0,LA)], 0.1)
L((18.5,6.3),'living',1)
L((19.3,12.0),'bedroom',1); L((19.3,9.3),'bedroom',1)
L((24.9,4.0),'bedroom',1); L((28.5,4.0),'bathroom',1)
L((24.9,6.7),'kitchen',1); L((28.5,6.7),'corridor',1)
L((24.0,11.5),'storeroom',1); L((27.6,12.6),'storeroom',1)
D((21.7,12.0),0.8); D((21.7,9.3),0.8); D((18.0,8.05),0.8)
D((23.14,6.5),0.9); D((23.14,5.0),0.9)
D((27.0,6.7),0.9); D((28.5,5.5),0.8); D((24.9,5.5),0.9)
D((22.9,12.0),0.8); D((25.18,12.5),0.8)

# ================= UNIT 2 =================
W([(xL,-4.6),(xc,-4.6)], 0.1)
W([(16.7,-2.0),(xk,-2.0)], 0.1)
W([(16.7,1.43),(xk,1.43)], 0.1)
W([(xk,-2.0),(xk,Y12r)], 0.1)
W([(25.0,LB),(25.0,Y12r)], 0.3)          # shaft13 bar + hall/kitchen divider
W([(23.04,2.48),(24.89,2.48)], 0.15)     # shaft13 horizontal bar bottom
W([(28.0,LB),(28.0,Y12r)], 0.1)          # kitchen/bath
W([(25.15,Y3),(25.15,-6.08)], 0.1)       # below-elev hall | store wing
L((18.5,-0.3),'living',2)
L((19.3,-5.9),'bedroom',2); L((19.3,-3.3),'bedroom',2); L((19.3,3.0),'bedroom',2)
L((23.8,1.5),'corridor',2); L((26.5,1.5),'kitchen',2); L((29.0,1.5),'bathroom',2)
L((24.0,-6.5),'corridor',2); L((27.6,-6.7),'storeroom',2)
D((21.7,-5.9),0.8); D((21.7,-3.3),0.8); D((18.0,-2.0),0.8); D((18.0,1.43),0.8)
D((22.9,1.0),0.9); D((25.0,0.5),0.9); D((28.0,1.5),0.8)
D((22.9,-6.5),0.8); D((25.15,-6.7),0.8)

if __name__ == '__main__':
    print('=== FULL ===')
    simulate(walls, labels, doors, FAC)
