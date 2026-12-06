import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from builder import (outline, cores, core_u, to_d, to_xy, FAC, build, check_doors, connectivity)

T = 0.15   # core wall / demising thickness
P = 0.12   # internal partition thickness

def core_ring(poly, t=T):
    return list(poly.buffer(t/2 - 0.02, join_style=2).exterior.coords)

stair1 = cores[1][1]; stair2 = cores[2][1]
elev1 = cores[3][1]; elev2 = cores[0][1]
shaft1 = cores[4][1]; shaft2 = cores[5][1]
for nm, c in [('stair1',stair1),('stair2',stair2),('elev1',elev1),('elev2',elev2),('shaft1',shaft1),('shaft2',shaft2)]:
    print(nm, [round(b,3) for b in c.bounds])

def partition(XS=22.4, X0S=11.5, L1Y=5.3, L1N=10.6, L2Y=3.25, L2N=10.6, X3W=34.2, strip3=False):
    walls = []
    def W(path, t=P):
        walls.append({'path': path, 'thickness': t})
    for c in [stair1, stair2, elev1, elev2, shaft1, shaft2]:
        W(core_ring(c), T)
    # landing 1
    W([[8.8, L1Y], [8.8, L1N]])
    W([[8.8, L1N], [10.265, L1N]])
    W([[8.8, L1Y], [13.055, L1Y]])
    W([[13.055, L1Y], [13.055, 14.18]])
    W([[X0S, L1Y], [X0S, 2.21]])
    W([[XS, 2.16], [XS, 14.18]])
    # landing 2
    W([[30.185, L2Y], [30.185, 7.03]])
    W([[30.185, L2Y], [X3W, L2Y]])
    W([[X3W, L2Y], [X3W, L2N]])
    W([[X3W, L2N], [32.955, L2N]])
    W([[32.955, 11.95], [32.955, 12.4]])
    if strip3:
        W([[30.185, L2Y], [30.185, 0.69]])
    else:
        W([[X3W, L2Y], [X3W, 0.69]])
    return walls

labels = [
    {'at': [5.0, 8.0], 'type': 'living', 'unit': 0},
    {'at': [17.0, 8.0], 'type': 'living', 'unit': 1},
    {'at': [26.0, 8.0], 'type': 'living', 'unit': 2},
    {'at': [38.0, 8.0], 'type': 'living', 'unit': 3},
    {'at': [11.0, 6.0], 'type': 'corridor'},
    {'at': [33.5, 4.0], 'type': 'corridor'},
]

if __name__ == '__main__':
    import itertools, sys
    if len(sys.argv) > 1 and sys.argv[1] == 'scan':
        for XS, X3W, L2Y, strip3 in itertools.product([22.0,22.4,22.8],[33.8,34.2,34.6],[2.6,3.25],[False,True]):
            walls = partition(XS=XS, X3W=X3W, L2Y=L2Y, strip3=strip3)
            lb = [dict(l) for l in labels]
            lb[5]['at'] = [X3W-0.7, L2Y+0.7]
            _,_,probs,unl,ua = build(walls, lb, [], verbose=False)
            if probs or unl: 
                print('skip', XS, X3W, L2Y, strip3, probs, unl); continue
            print('XS=%.1f X3W=%.1f L2Y=%.2f s3=%d ->'% (XS,X3W,L2Y,strip3),
                  {k: round(v,1) for k,v in sorted(ua.items())})
    else:
        walls = partition()
        spaces, assigned, probs, unl, ua = build(walls, labels, [])
        print('targets gross ~: 0:108 1:107.5 2:92 3:92')
