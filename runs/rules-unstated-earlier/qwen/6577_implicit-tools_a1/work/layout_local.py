import json
import numpy as np
from shapely.geometry import Polygon, box, Point
import design as D

walls = []
labels = []
doors = []

def W(path, t=0.12):
    walls.append({'path': [[round(float(x),3), round(float(y),3)] for x,y in path], 'thickness': t})
def Lab(u, v, typ, unit=None):
    d = {'at': [round(float(u),3), round(float(v),3)], 'type': typ}
    if unit is not None: d['unit'] = unit
    labels.append(d)
def Door(u, v, width=0.85, kind='room'):
    doors.append({'at': [round(float(u),3), round(float(v),3)], 'width': width, 'kind': kind})

# slab cuts per unit
slab = {}
for k, idx in enumerate(D.order):
    slab[idx] = (D.cuts[k], D.cuts[k+1])

# stair local bounds (u0,u1,v0,v1) and vestibule hall v-range
ST = {
 'S3': (0.0, 2.566, 0.0, 4.03),
 'S2': (13.42, 15.99, -0.03, 4.005),
 'S4': (29.93, 32.48, 2.70, 6.77),
 'S0': (46.27, 48.86, 2.70, 6.76),
 'S1': (62.79, 65.36, 5.88, 9.91),
}
# hall v-range per unit (= vestibule v-range)
HV = {1:(-1.38,-0.03), 4:(-1.38,-0.03), 2:(1.35,2.70), 3:(1.35,2.70),
      5:(1.35,2.70), 6:(1.35,2.70), 7:(4.53,5.88), 8:(4.53,5.88)}
# facade inner v-levels per unit (vl, vr)
FV = {1:(-4.5,4.0), 4:(-4.5,4.0), 2:(-4.5,6.75), 3:(-1.73,6.75),
      5:(-1.73,6.75), 6:(-1.73,6.75), 7:(1.45,9.9), 8:(1.45,9.9)}
# hall u-extent and entry side
HE = {4:(3.2,13.42,'R'), 1:(15.99,22.8,'L'), 2:(22.8,29.93,'R'), 3:(32.48,39.2,'L'),
      5:(39.2,46.27,'R'), 6:(48.86,55.6,'L'), 7:(55.6,62.79,'R'), 8:(65.36,72.37,'L')}

def template(idx, bed_split, kitchen_split, bw, bd, heavy=False, med=False):
    a, b, side = HE[idx]
    h0, h1 = HV[idx]
    vl, vr = FV[idx]
    su0, su1 = slab[idx]
    th = 0.16 if heavy else (0.14 if med else 0.10)   # hall walls
    tp = 0.20 if heavy else (0.18 if med else 0.12)   # partitions
    tb = 0.18 if heavy else (0.16 if med else 0.12)   # bath walls
    tk = 0.20 if heavy else (0.16 if med else 0.0)    # kitchen divider
    # bedroom u extent (extends to slab cut on entry side)
    if side == 'L':
        bu0, bu1 = su0, b
    else:
        bu0, bu1 = a, su1
    # hall spine walls
    W([(bu0, h0), (bu1, h0)], th)          # hall/bedroom bottom (also vest bottom)
    W([(a, h1), (b, h1)], th)              # hall/living top
    # bedroom divider
    W([(bed_split, vl-1.0), (bed_split, h0)], tp)
    # living/kitchen divider
    W([(kitchen_split, h1), (kitchen_split, vr+1.5)], tk)
    # bathroom at entry end of v-high side
    if side == 'L':
        bx0, bx1 = a, a+bw
    else:
        bx0, bx1 = b-bw, b
    by0, by1 = h1, h1+bd
    W([(bx0, by0), (bx0, by1)], tb)
    W([(bx1, by0), (bx1, by1)], tb)
    W([(bx0, by1), (bx1, by1)], tb)
    # labels
    Lab((a+b)/2, (h0+h1)/2, 'corridor', idx)
    # bedrooms: bedA entry-side, bedB far-side
    if side == 'L':
        bedA = (bu0, bed_split); bedB = (bed_split, bu1)
    else:
        bedA = (bed_split, bu1); bedB = (bu0, bed_split)
    Lab((bedA[0]+bedA[1])/2, (vl+h0)/2, 'bedroom', idx)
    Lab((bedB[0]+bedB[1])/2, (vl+h0)/2, 'bedroom', idx)
    # living label: v-high side away from bath & kitchen
    if side == 'L':
        liv_u = (bx1+kitchen_split)/2
    else:
        liv_u = (kitchen_split+bx0)/2
    Lab(liv_u, (by1+vr)/2, 'living', idx)
    # kitchen label
    if side == 'L':
        kit_u = (kitchen_split+b)/2
    else:
        kit_u = (a+kitchen_split)/2
    Lab(kit_u, (h1+vr)/2, 'kitchen', idx)
    Lab((bx0+bx1)/2, (by0+by1)/2, 'bathroom', idx)
    # doors
    vm = (h0+h1)/2
    if side == 'L':
        Door(a, vm, 1.0, 'entrance')
    else:
        Door(b, vm, 1.0, 'entrance')
    # bedroom doors into hall (within [a,b])
    dA = (max(a,bedA[0]) + min(b,bedA[1]))/2
    dB = (max(a,bedB[0]) + min(b,bedB[1]))/2
    Door(dA, h0, 0.85); Door(dB, h0, 0.85)
    # living door
    Door(liv_u, h1, 0.85)
    # bath door
    Door((bx0+bx1)/2, h1, 0.75)
    # kitchen door to hall
    Door(kit_u, h1, 0.85)
    if heavy or med:
        Door(kitchen_split, (h1+vr)/2, 0.9)   # kitchen <-> living

# ---- 3.5-room units (template) ----
# params: bed_split, kitchen_split, bath width, bath depth
template(1, 19.0, 21.0, 2.1, 2.0, med=True)
template(2, 26.5, 25.1, 2.1, 2.0)
template(3, 35.4, 37.4, 2.1, 2.0, med=True)
template(5, 43.0, 41.3, 2.1, 2.0, med=True)
template(6, 51.9, 53.9, 2.1, 2.0, med=True)
template(7, 59.2, 57.9, 2.1, 2.0, med=True)
template(8, 68.9, 70.07, 2.1, 2.2, heavy=True)

# ---- unit 4: 4.5-room (3 bedrooms), u 3..14, entry R via V2 ----
def unit4():
    idx = 4
    a, b, side = HE[idx]; h0, h1 = HV[idx]; vl, vr = FV[idx]
    su0, su1 = slab[idx]
    bu0, bu1 = a, su1   # entry R -> bedroom extends to right slab cut
    W([(bu0, h0), (bu1, h0)], 0.10)
    W([(a, h1), (b, h1)], 0.10)
    # 3 bedrooms on v-low side, splits
    s1, s2 = 6.9, 10.3
    W([(s1, vl-1.0), (s1, h0)], 0.12)
    W([(s2, vl-1.0), (s2, h0)], 0.12)
    # living/kitchen open divider on v-high side
    ks = 11.0
    W([(ks, h1), (ks, vr+1.5)], 0.0)
    # bath at entry end (right), kept clear of stair S2 (u>=13.42)
    bx0, bx1 = 11.22, 13.42; by0, by1 = h1, h1+2.0
    W([(bx0, by0), (bx0, by1)], 0.12)
    W([(bx1, by0), (bx1, by1)], 0.12)
    W([(bx0, by1), (bx1, by1)], 0.12)
    Lab((a+b)/2, (h0+h1)/2, 'corridor', idx)
    Lab((bu0+s1)/2, (vl+h0)/2, 'bedroom', idx)
    Lab((s1+s2)/2, (vl+h0)/2, 'bedroom', idx)
    Lab((s2+bu1)/2, (vl+h0)/2, 'bedroom', idx)
    Lab((a+ks)/2, (by1+vr)/2, 'living', idx)
    Lab(12.3, 3.0, 'kitchen', idx)
    Lab((bx0+bx1)/2, (by0+by1)/2, 'bathroom', idx)
    vm = (h0+h1)/2
    Door(b, vm, 1.0, 'entrance')
    Door((a+s1)/2, h0, 0.85); Door((s1+s2)/2, h0, 0.85); Door((s2+b)/2, h0, 0.85)
    Door((a+ks)/2, h1, 0.85)
    Door((bx0+bx1)/2, h1, 0.75)
    Door(ks, 3.0, 0.9)                       # kitchen open to living
unit4()

# ---- unit 0: wraps S3, entry into S3 bottom edge ----
def unit0():
    idx = 0
    b04 = D.cuts[1]
    W([(-1.3, -0.85), (-1.3, 5.6)], 0.12)     # hall / living divider
    W([(-5.6, -0.85), (b04, -0.85)], 0.10)    # hall / bottom rooms
    W([(-2.2, -5.5), (-2.2, -0.85)], 0.12)    # bedA / bedB
    W([(0.75, -5.5), (0.75, -0.85)], 0.12)    # bedB / kitchen+bath
    W([(0.75, -2.55), (b04, -2.55)], 0.12)    # kitchen / bath
    Lab(0.9, -0.42, 'corridor', idx)
    Lab(-3.2, 2.0, 'living', idx)
    Lab(-3.7, -2.7, 'bedroom', idx)
    Lab(-0.65, -2.7, 'bedroom', idx)
    Lab(2.2, -3.5, 'kitchen', idx)
    Lab(2.2, -1.7, 'bathroom', idx)
    Lab((2.566+b04)/2, 2.0, 'storeroom', idx)
    Door(1.3, 0.0, 1.0, 'entrance')          # into S3 bottom edge
    Door(-1.3, -0.42, 0.85)                  # hall->living
    Door(-3.7, -0.85, 0.85)                  # living->bedA
    Door(-0.65, -0.85, 0.85)                 # hall->bedB
    Door(2.2, -0.85, 0.85)                   # hall->bath
    Door(2.2, -2.55, 0.85)                   # bath->kitchen
    Door((2.566+b04)/2, 0.0, 0.85)           # hall->storeroom
unit0()

# ---- shared walls: demising, stair rings, vestibule sides ----
def shared():
    # demising walls at cuts
    stair_cuts = {14.0:'S2', 30.6:'S4', 47.0:'S0', 63.6:'S1'}
    for k in range(1, len(D.cuts)-1):
        c = D.cuts[k]
        top = 12.0
        for key,(su0,su1,sv0,sv1) in ST.items():
            if su0-0.01 <= c <= su1+0.01 and key!='S3':
                top = {'S2':-1.38,'S4':1.35,'S0':1.35,'S1':4.53}[key]
        W([(c, -6.0), (c, top)], 0.30)
    # stair rings (actual core exterior)
    for c in D.inp['cores']:
        ext = [D.L(p) for p in c['polygon']['exterior']]
        W(ext + [ext[0]], 0.12)
    # vestibule side walls (connect vest bottom h0 to stair bottom)
    for key,(su0,su1,sv0,sv1) in ST.items():
        if key=='S3': continue
        h0 = {'S2':-1.38,'S4':1.35,'S0':1.35,'S1':4.53}[key]
        W([(su0, h0), (su0, sv0)], 0.15)
        W([(su1, h0), (su1, sv0)], 0.15)
    # vestibule -> stair doors (in stair bottom edge)
    for key,(su0,su1,sv0,sv1) in ST.items():
        if key=='S3': continue
        Door((su0+su1)/2, sv0, 1.0, 'room')
shared()

# public corridor labels at vestibule centres
Lab(14.705, -0.705, 'corridor')
Lab(31.205, 2.025, 'corridor')
Lab(47.565, 2.025, 'corridor')
Lab(64.075, 5.205, 'corridor')

