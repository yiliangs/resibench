import json, math, sys
import numpy as np
from analyze2 import A, toloc, toglob, inp

FAC = 0.30
TU = 0.25   # demising unit/unit and unit/corridor
TI = 0.12   # internal
TC = 0.15   # unit/core

U = 17.18          # west/east split
VN = 4.82          # north line (corridor / north units)
VS = 0.33          # south line
MIR = 5.15         # mirror v' = MIR - v

# unit0 internal lines (west-north)
b0_hall = 7.20     # bath+hall band top
b0_split = 14.70   # bath | hall
b0_ktop = 9.60     # kitchen niche top
b0_liv = 12.75     # living | bedroom
# unit2 internal lines (east-north)
b2_hall = 7.20
b2_hallu = 18.75
b2_bathu = 20.95
b2_liv = 11.30
b2_bedu = 20.30

def mir(p):
    return [p[0], round(MIR - p[1], 4)]

main = []
unit0 = []
unit2 = []
def W(lst, pts, t):
    lst.append({'path': pts, 'thickness': t})

labels = []
def L(p, typ, unit=None):
    labels.append({'at': p, 'type': typ, 'unit': unit})

doors = []
def D(p, w, kind):
    doors.append({'at': p, 'width': w, 'kind': kind})

# ---- main demising lines ----
W(main, [[12.0, VN], [20.31, VN]], TU)
W(main, [[20.31, VN], [20.31, 3.70]], TC)
W(main, [[20.31, 3.70], [23.80, 3.70]], TC)
W(main, [[20.31, VN], [24.70, VN]], TI)
W(main, [[12.0, VS], [20.31, VS]], TU)
W(main, [[20.31, VS], [20.31, 1.44]], TC)
W(main, [[20.31, 1.44], [23.80, 1.44]], TC)
W(main, [[20.31, VS], [24.70, VS]], TI)
W(main, [[U, VN], [U, 15.95]], TU)
W(main, [[U, VS], [U, -10.85]], TU)
sh = [toloc(p) for p in inp['cores'][1]['polygon']]
W(main, sh + [sh[0]], 0.12)

# ---- unit 0 (west-north, 2.5) ----
W(unit0, [[12.0, b0_hall], [U, b0_hall]], TI)
W(unit0, [[b0_split, VN], [b0_split, b0_hall]], TI)
W(unit0, [[b0_split, b0_hall], [b0_split, b0_ktop]], 0.0)
W(unit0, [[12.0, b0_ktop], [b0_split, b0_ktop]], 0.0)
W(unit0, [[12.0, b0_liv], [U, b0_liv]], TI)
L([13.6, 5.9], 'bathroom', 0)
L([15.9, 5.9], 'corridor', 0)
L([13.4, 8.3], 'kitchen', 0)
L([15.9, 9.5], 'living', 0)
L([14.5, 13.5], 'bedroom', 0)
D([15.9, VN], 0.95, 'entrance')
D([b0_split, 6.0], 0.8, 'room')
D([15.9, b0_hall], 0.85, 'room')
D([15.9, b0_liv], 0.85, 'room')

# ---- unit 2 (east-north, 3.5) ----
W(unit2, [[U, b2_hall], [23.80, b2_hall]], TI)
W(unit2, [[b2_hallu, VN], [b2_hallu, b2_hall]], TI)
W(unit2, [[b2_bathu, VN], [b2_bathu, b2_hall]], TI)
W(unit2, [[U, b2_liv], [23.80, b2_liv]], TI)
W(unit2, [[b2_bedu, b2_liv], [b2_bedu, 15.95]], TI)
L([18.0, 6.0], 'corridor', 2)
L([19.8, 6.0], 'bathroom', 2)
L([22.2, 6.0], 'kitchen', 2)
L([20.0, 9.3], 'living', 2)
L([18.6, 13.5], 'bedroom', 2)
L([21.9, 13.5], 'bedroom', 2)
L([22.6, 4.3], 'storeroom', 2)
D([18.0, VN], 0.95, 'entrance')
D([b2_hallu, 6.0], 0.8, 'room')
D([18.0, b2_hall], 0.85, 'room')
D([22.2, b2_hall], 0.85, 'room')
D([18.6, b2_liv], 0.85, 'room')
D([21.9, b2_liv], 0.85, 'room')
D([22.6, VN], 0.8, 'room')

walls = list(main)
for w in unit0 + unit2:
    walls.append(w)
    walls.append({'path': [mir(p) for p in w['path']], 'thickness': w['thickness']})
for l in list(labels):
    labels.append({'at': mir(l['at']), 'type': l['type'], 'unit': l['unit'] + 1})
for d in list(doors):
    doors.append({'at': mir(d['at']), 'width': d['width'], 'kind': d['kind']})

L([15.3, 2.6], 'corridor', None)

out = {'facade': FAC,
       'walls': [{'path': [toglob(p) for p in w['path']], 'thickness': w['thickness']} for w in walls],
       'labels': [{'at': toglob(l['at']), 'type': l['type'], **({'unit': l['unit']} if l['unit'] is not None else {})} for l in labels],
       'doors': [{'at': toglob(d['at']), 'width': d['width'], 'kind': d['kind']} for d in doors]}
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))
