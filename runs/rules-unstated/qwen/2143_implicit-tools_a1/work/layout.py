import json
from engine import *

WL = []; LL = []; DL = []
def add(w): WL.append(w)
def lab(u, v, t, unit=None):
    d = {'at': [u, v], 'type': t}
    if unit is not None: d['unit'] = unit
    LL.append(d)
def door(u, v, width, kind): DL.append({'at': [u, v], 'width': width, 'kind': kind})

UVEST = 22.5   # west edge of public entrance halls

# ---------------- demising walls ----------------
add(H(-5.93, 16.3, 30.5, 0.3))    # W1  faces -6.08 / -5.78
add(H(3.195, 16.3, 30.5, 0.15))
add(H(12.421, 16.3, 30.5, 0.3))

# ---------------- public entrance halls ----------------
add(V(UVEST, -8.3, -5.93, 0.2))
add(H(-8.3, UVEST, 30.5, 0.2))
lab(27.6, -7.2, 'corridor')
add(V(UVEST, 12.42, 14.9, 0.2))
add(H(14.9, UVEST, 30.5, 0.2))
lab(27.6, 13.7, 'corridor')
door(27.6, -5.93, 0.95, 'room')   # stair 13 -> hall S
door(27.6, 12.42, 0.95, 'room')   # stair 7 -> hall N
# shafts inside halls: enclose
for (u0,u1,v0,v1) in [(26.503,26.746,-6.819,-6.075),(29.329,30.013,-6.204,-6.076)]:
    add(V(u0-0.05, v0, v1, 0.1)); add(V(u1+0.05, v0, v1, 0.1)); add(H(v0-0.05, u0, u1, 0.1))
for (u0,u1,v0,v1) in [(26.546,26.781,12.578,13.311),(29.369,30.07,12.57,12.694)]:
    add(V(u0-0.05, v0, v1, 0.1)); add(V(u1+0.05, v0, v1, 0.1)); add(H(v1+0.05, u0, u1, 0.1))

# ---------------- unit 1 : south end, 3.5 ----------------
add(V(22.5, -13.7, -5.93, 0.1))
add(H(-10.67, 16.3, 22.5, 0.1))
add(H(-9.5, 22.5, 30.5, 0.1))
add(V(26.5, -13.7, -9.5, 0.1))
add(V(28.4, -13.7, -9.5, 0.1))
lab(19.4, -8.3, 'living', 1)
lab(19.4, -12.1, 'bedroom', 1)
lab(24.4, -11.6, 'bedroom', 1)
lab(27.4, -11.6, 'kitchen', 1)
lab(29.4, -11.6, 'bathroom', 1)
lab(26.4, -8.9, 'corridor', 1)
door(26.2, -8.3, 1.0, 'entrance')
door(22.5, -8.9, 0.85, 'room')
door(24.4, -9.5, 0.85, 'room')
door(27.4, -9.5, 0.85, 'room')
door(29.4, -9.5, 0.75, 'room')
door(19.4, -10.67, 0.85, 'room')

# ---------------- unit 3 : mid-south, 4.5 ----------------
add(H(-3.14, 16.3, 22.32, 0.2))
add(H(-3.044, 21.5, 30.5, 0.2))
add(H(-3.19, 22.32, 25.11, 0.1))
add(V(21.5, -3.14, 3.195, 0.1))
add(H(-1.84, 21.5, 30.5, 0.1))
add(V(22.94, -1.84, 3.195, 0.1))
add(H(0.9, 22.94, 24.74, 0.1))
add(V(24.74, 0.9, 3.195, 0.1))
add(V(25.14, -1.84, 3.195, 0.12))
add(V(27.8, -1.84, 3.195, 0.1))
add(H(2.75, 22.94, 24.84, 0.1))
add(H(3.035, 22.99, 24.84, 0.17))
add(H(1.9, 24.84, 25.09, 0.3))
add(H(-3.43, 22.32, 25.11, 0.38))
# lift 4 / shaft 6 / shaft 9 enclosure
add(V(22.42, -5.78, -3.04, 0.2))
add(V(24.97, -5.78, -3.04, 0.29))
add(H(-5.64, 22.32, 24.97, 0.28))
add(V(22.88, -5.38, -4.51, 0.3))
add(V(22.63, -5.52, -5.32, 0.22))
add(H(-5.245, 22.74, 24.82, 0.29))
add(V(22.96, -4.51, -3.62, 0.14))
add(V(22.705, -4.51, -3.62, 0.37))
lab(19.0, 0.0, 'living', 3)
lab(19.0, -4.5, 'bedroom', 3)
lab(26.2, -2.5, 'corridor', 3)
lab(22.2, 0.5, 'kitchen', 3)
lab(23.8, -0.5, 'bathroom', 3)
lab(23.8, 1.8, 'bathroom', 3)
lab(26.4, 0.6, 'bedroom', 3)
lab(29.1, 0.6, 'bedroom', 3)
door(26.4, -3.044, 1.0, 'entrance')
door(21.5, -2.5, 0.9, 'room')     # hall -> living
door(19.0, -3.14, 0.85, 'room')   # hall -> master
door(22.2, -1.84, 0.85, 'room')   # hall -> kitchen
door(23.8, -1.84, 0.75, 'room')   # hall -> bath
door(26.4, -1.84, 0.85, 'room')
door(29.1, -1.84, 0.85, 'room')
door(21.5, 0.5, 1.4, 'room')      # kitchen <-> living
door(22.94, 1.8, 0.7, 'room')     # WC <-> kitchen

# ---------------- unit 0 : mid-north, 4.5 ----------------
add(V(21.2, 3.16, 9.664, 0.1))
add(H(8.33, 21.2, 30.5, 0.1))
add(H(7.62, 21.2, 22.91, 0.1))
add(H(5.9, 23.26, 25.5, 0.1))
add(V(25.5, 3.16, 8.33, 0.1))
add(V(27.94, 3.16, 8.33, 0.1))
add(H(9.664, 16.3, 25.13, 0.2))
add(H(9.564, 22.39, 30.5, 0.2))
add(H(9.96, 22.39, 25.13, 0.38))
# shafts 1 & 2 enclosure
add(V(22.91, 3.16, 7.62, 0.12))
add(V(23.26, 3.16, 7.62, 0.12))
add(H(6.41, 22.96, 23.21, 0.13))
add(H(7.67, 22.91, 23.26, 0.1))
# lift 3 / shaft 11 enclosure
add(V(22.49, 9.764, 12.27, 0.2))
add(V(25.002, 9.764, 12.27, 0.28))
add(V(30.088, -5.78, -3.04, 0.05))
add(V(30.088, 9.56, 12.27, 0.05))
add(V(23.03, 3.27, 4.76, 0.12))
add(V(24.878, 2.05, 3.195, 0.08))
add(H(1.015, 24.79, 25.08, 0.13))
add(V(22.81, 10.145, 11.07, 0.44))
add(V(23.05, 10.145, 11.07, 0.04))
add(H(11.915, 22.39, 25.13, 0.45))
add(H(12.205, 22.39, 25.13, 0.13))
add(V(22.71, 9.764, 11.07, 0.44))
add(V(23.0, 9.764, 11.07, 0.14))
add(V(22.96, 11.07, 11.84, 0.22))
add(H(11.785, 23.07, 24.87, 0.2))
lab(18.8, 6.0, 'living', 0)
lab(19.0, 11.0, 'bedroom', 0)
lab(26.2, 8.95, 'corridor', 0)
lab(22.0, 5.4, 'bathroom', 0)
lab(24.4, 7.1, 'kitchen', 0)
lab(24.4, 4.5, 'storeroom', 0)
lab(26.7, 5.8, 'bedroom', 0)
lab(29.1, 5.8, 'bedroom', 0)
door(26.4, 9.564, 1.0, 'entrance')
door(21.2, 8.95, 0.9, 'room')     # hall -> living
door(21.0, 9.664, 0.85, 'room')   # hall -> master
door(22.0, 7.62, 0.75, 'room')    # hall -> bath
door(24.4, 8.33, 0.85, 'room')    # hall -> kitchen
door(26.7, 8.33, 0.85, 'room')
door(29.1, 8.33, 0.85, 'room')
door(25.5, 4.5, 0.75, 'room')     # bedB -> storeroom

# ---------------- unit 2 : north end, 3.5 ----------------
add(V(22.5, 12.42, 20.2, 0.1))
add(H(17.386, 16.3, 22.5, 0.1))
add(H(16.0, 22.5, 30.5, 0.1))
add(V(26.5, 16.0, 20.2, 0.1))
add(V(28.4, 16.0, 20.2, 0.1))
lab(19.4, 15.0, 'living', 2)
lab(19.4, 18.7, 'bedroom', 2)
lab(24.4, 18.0, 'bedroom', 2)
lab(27.4, 18.0, 'kitchen', 2)
lab(29.4, 18.0, 'bathroom', 2)
lab(26.4, 15.45, 'corridor', 2)
door(26.2, 14.9, 1.0, 'entrance')
door(22.5, 15.45, 0.85, 'room')
door(24.4, 16.0, 0.85, 'room')
door(27.4, 16.0, 0.85, 'room')
door(29.4, 16.0, 0.75, 'room')
door(19.4, 17.386, 0.85, 'room')

if __name__ == '__main__':
    ua, cov, rooms, unl = evaluate(WL, LL, DL, facade=0.28)
    out = build(WL, LL, DL, facade=0.28)
    json.dump(out, open('/home/agent/work/layout.json', 'w'))
    print('walls', len(WL), 'labels', len(LL), 'doors', len(DL))
