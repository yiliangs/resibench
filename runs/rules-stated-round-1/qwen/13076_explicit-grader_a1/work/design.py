from geom import *

W = []
L = []
D = []
def w(path, t):
    W.append({'path': [[round(x,4),round(y,4)] for x,y in path], 'thickness': t})
def lab(x, y, t, u=None):
    d = {'at': [x, y], 'type': t}
    if u is not None: d['unit'] = u
    L.append(d)
def door(x, y, wid, kind, orient):
    D.append({'at': [x, y], 'width': wid, 'kind': kind, 'orient': orient})

# ---------------- core enclosure / demising ----------------
w([[5.40,7.98],[11.20,7.98]], 0.40)      # A stair south
w([[11.00,8.80],[13.15,8.80]], 0.28)     # B stair SE step
w([[11.20,7.90],[11.20,8.85]], 0.26)     # B2 stair east lower
w([[13.12,8.70],[13.12,10.95]], 0.26)    # C stair east / elevator west
w([[13.00,9.18],[15.20,9.18]], 0.28)     # D elevator+shaft south
w([[14.50,9.10],[14.50,10.95]], 0.26)    # E elevator east / shaft west
w([[15.03,9.10],[15.03,10.95]], 0.26)    # F shaft east
w([[5.40,10.90],[17.70,10.90]], 0.30)    # G cores north + demising
w([[5.55,8.00],[5.55,10.95]], 0.26)      # H stair west

# ---------------- unit 0 (north) ----------------
w([[8.45,10.90],[8.45,20.60]], 0.15)
w([[10.00,10.90],[10.00,19.40]], 0.30)
w([[5.50,14.225],[8.45,14.225]], 0.15)
w([[10.00,16.275],[17.60,16.275]], 0.15)
w([[8.45,17.675],[10.00,17.675]], 0.15)
w([[13.50,16.275],[13.50,19.40]], 0.30)

lab(7.00, 17.50, 'bedroom', 0)     # bedroom A
lab(7.00, 12.50, 'kitchen', 0)
lab(9.20, 14.00, 'corridor', 0)    # hall
lab(9.20, 19.20, 'storeroom', 0)
lab(14.00, 13.50, 'living', 0)
lab(11.80, 17.60, 'bathroom', 0)
lab(15.50, 18.50, 'bedroom', 0)    # bedroom B

door(9.20, 10.90, 1.00, 'entrance', 'h')
door(8.45, 12.60, 0.85, 'room', 'v')
door(8.45, 16.50, 0.85, 'room', 'v')
door(10.00, 13.50, 0.85, 'room', 'v')
door(10.00, 17.00, 0.85, 'room', 'v')
door(9.20, 17.675, 0.85, 'room', 'h')
door(15.50, 16.275, 0.85, 'room', 'h')

# ---------------- unit 1 (south) ----------------
w([[5.525,-0.20],[5.525,7.98]], 0.30)     # V1
w([[7.475,-0.20],[7.475,6.60]], 0.30)     # V3
w([[7.475,6.525],[12.90,6.525]], 0.30)  # arm south wall
w([[12.90,-0.20],[12.90,9.20]], 0.30)   # V2
w([[-0.20,4.00],[5.525,4.00]], 0.30)      # H1
w([[7.475,3.275],[12.90,3.275]], 0.30)  # H2
w([[7.475,5.075],[12.90,5.075]], 0.30)
w([[15.03,9.18],[17.60,9.18]], 0.30)     # loggia store  # H3

lab(2.50, 6.00, 'bedroom', 1)      # bed A
lab(2.50, 2.00, 'bedroom', 1)      # bed B
lab(6.50, 5.00, 'corridor', 1)     # hall
lab(10.00, 1.80, 'kitchen', 1)
lab(10.00, 4.20, 'bathroom', 1)
lab(10.00, 5.80, 'storeroom', 1)
lab(15.00, 2.50, 'living', 1)
lab(16.30, 10.00, 'storeroom', 1)

door(6.50, 7.98, 1.00, 'entrance', 'h')
door(5.525, 6.00, 0.85, 'room', 'v')
door(5.525, 2.00, 0.85, 'room', 'v')
door(7.475, 1.80, 0.85, 'room', 'v')
door(7.475, 4.20, 0.85, 'room', 'v')
door(11.50, 6.525, 0.85, 'room', 'h')
door(12.90, 7.20, 0.85, 'room', 'v')
door(16.30, 9.18, 0.85, 'room', 'h')

if __name__ == '__main__':
    polys = report(W, L)
