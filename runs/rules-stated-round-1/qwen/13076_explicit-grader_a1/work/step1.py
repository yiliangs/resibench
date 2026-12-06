from geom import *

W = []
def w(path, t):
    W.append({'path': path, 'thickness': t})

# core enclosure / demising
w([[5.40,7.98],[11.20,7.98]], 0.40)      # A stair south
w([[11.00,8.80],[13.15,8.80]], 0.28)     # B stair SE step
w([[13.12,8.70],[13.12,10.95]], 0.26)    # C stair east / elevator west
w([[13.00,9.18],[15.20,9.18]], 0.28)     # D elevator+shaft south
w([[14.50,9.10],[14.50,10.95]], 0.26)    # E elevator east / shaft west
w([[15.03,9.10],[15.03,10.95]], 0.26)    # F shaft east
w([[5.40,10.90],[17.70,10.90]], 0.30)    # G cores north + demising
w([[5.55,8.00],[5.55,10.95]], 0.26)      # H stair west

polys = report(W)
