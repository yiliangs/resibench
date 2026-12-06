import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from builder import (outline, cores, core_u, to_d, to_xy, FAC, build, check_doors, connectivity)
from design import partition, core_ring, stair1, stair2, elev1, elev2, shaft1, shaft2

T = 0.15; P = 0.12
PARAMS = dict(XS=22.5, X0S=11.5, L1Y=5.3, L1N=10.6, L2Y=2.2, L2N=11.95, X3W=34.9, strip3=False)
walls = partition(**PARAMS)
def W(path, t=P):
    walls.append({'path': path, 'thickness': t})
labels = []; doors = []
def L(at, ty, u=None):
    d = {'at': at, 'type': ty}
    if u is not None: d['unit'] = u
    labels.append(d)
def D(at, w, kind='room'):
    doors.append({'at': at, 'width': w, 'kind': kind})

# ---------------- UNIT 0 ----------------
W([[9.0, 2.22], [9.0, 5.3]])            # living/kitchen
W([[3.4, 3.76], [3.4, 7.6]])            # dining/living
W([[0.0, 7.6], [9.0, 7.6]])             # living+dining north
W([[6.3, 7.6], [6.3, 9.4]])             # bath east
W([[3.4, 7.6], [3.4, 9.4]])             # storage east / bath west
W([[0.0, 9.4], [6.3, 9.4]])             # storage+bath north / hall arm
W([[0.0, 10.6], [10.265, 10.6]])        # beds south
W([[4.0, 10.6], [4.0, 15.22]])          # bed1/bed2
W([[6.9, 10.6], [6.9, 15.22]])          # bed2/bed3
L([5.5, 4.8], 'living', 0)
L([2.0, 4.8], 'dining', 0)
L([10.3, 3.6], 'kitchen', 0)
L([2.4, 12.9], 'bedroom', 0)
L([5.4, 12.9], 'bedroom', 0)
L([8.5, 12.9], 'bedroom', 0)
L([4.8, 8.5], 'bathroom', 0)
L([2.0, 8.5], 'storeroom', 0)
L([7.8, 9.0], 'corridor', 0)
D([8.8, 9.3], 1.0, 'entrance')
D([7.6, 7.6], 0.9)          # living->hall
D([2.8, 10.6], 0.8)         # bed1
D([5.4, 10.6], 0.8)         # bed2
D([8.0, 10.6], 0.8)         # bed3
D([6.3, 8.5], 0.7)          # bath
D([2.2, 9.4], 0.7)          # storage
D([9.0, 3.8], 0.8)          # kitchen
D([3.4, 5.0], 0.8)          # dining

# ---------------- UNIT 1 ----------------
W([[14.3, 2.22], [14.3, 5.3]])          # kitchen/dining
W([[16.0, 1.74], [16.0, 7.0]])          # dining+living / hall
W([[16.0, 7.0], [16.0, 8.8]])           # bath west / hall east
W([[13.055, 5.3], [16.0, 5.3]])         # kitchen+dining north / hall south
W([[16.0, 7.0], [22.5, 7.0]])           # living north
W([[18.4, 7.0], [18.4, 8.8]])           # bath/storage
W([[16.0, 8.8], [22.5, 8.8]])           # bath+storage north / hall arm
W([[13.055, 10.0], [22.5, 10.0]])       # beds south
W([[16.2, 10.0], [16.2, 14.18]])        # bed1/bed2
W([[19.3, 10.0], [19.3, 14.18]])        # bed2/bed3
L([12.8, 3.6], 'kitchen', 1)
L([15.1, 3.6], 'dining', 1)
L([19.2, 4.6], 'living', 1)
L([14.5, 12.0], 'bedroom', 1)
L([17.7, 12.0], 'bedroom', 1)
L([20.8, 12.0], 'bedroom', 1)
L([17.2, 7.9], 'bathroom', 1)
L([20.4, 7.9], 'storeroom', 1)
L([14.5, 7.0], 'corridor', 1)
D([13.055, 6.5], 1.0, 'entrance')
D([13.6, 5.3], 0.8)         # kitchen
D([15.2, 5.3], 0.8)         # dining
D([16.0, 6.3], 0.9)         # living
D([16.0, 7.9], 0.7)         # bath
D([20.4, 8.8], 0.7)         # storage
D([14.5, 10.0], 0.8)        # bed1
D([17.7, 10.0], 0.8)        # bed2
D([20.8, 10.0], 0.8)        # bed3

# ---------------- UNIT 2 ----------------
W([[27.6, 0.2], [27.6, 6.5]])           # living east
W([[27.6, 6.5], [27.6, 8.5]])           # bath east
W([[22.4, 6.5], [27.6, 6.5]])           # living north
W([[24.4, 6.5], [24.4, 8.5]])           # storage/bath
W([[22.4, 8.5], [27.6, 8.5]])           # bath+storage north / arm
W([[22.4, 9.4], [30.185, 9.4]])         # beds south
W([[26.3, 9.4], [26.3, 12.68]])         # bed1/bed2
W([[27.6, 2.2], [30.185, 2.2]])         # hall south
W([[29.5, 0.69], [29.5, 2.2]])          # storage/kitchen
L([24.8, 4.0], 'living', 2)
L([32.0, 1.4], 'kitchen', 2)
L([28.5, 1.4], 'storeroom', 2)
L([28.9, 5.5], 'corridor', 2)
L([26.0, 7.5], 'bathroom', 2)
L([23.4, 7.5], 'storeroom', 2)
L([24.0, 11.0], 'bedroom', 2)
L([28.2, 11.0], 'bedroom', 2)
D([30.185, 4.5], 1.0, 'entrance')
D([27.6, 5.0], 0.9)         # living
D([29.8, 2.2], 0.8)         # kitchen
D([28.5, 2.2], 0.7)         # storage south
D([27.6, 7.5], 0.7)         # bath
D([23.4, 8.5], 0.7)         # storage west
D([24.0, 9.4], 0.8)         # bed1
D([28.0, 9.4], 0.8)         # bed2

# ---------------- UNIT 3 ----------------
W([[34.9, 7.0], [43.08, 7.0]])          # living+kitchen north / hall south
W([[39.4, 2.15], [39.4, 7.0]])          # living/kitchen
W([[37.0, 8.2], [37.0, 10.2]])          # bath west / hall main east
W([[37.0, 8.2], [39.6, 8.2]])           # bath north / arm
W([[39.6, 8.2], [39.6, 10.2]])          # bath east / hall pocket
W([[34.9, 10.2], [42.08, 10.2]])        # beds south
W([[37.8, 10.2], [37.8, 13.68]])        # bed1/bed2
L([36.8, 4.5], 'living', 3)
L([40.7, 4.5], 'kitchen', 3)
L([35.8, 8.6], 'corridor', 3)
L([38.0, 9.4], 'bathroom', 3)
L([36.0, 11.9], 'bedroom', 3)
L([40.0, 11.9], 'bedroom', 3)
D([34.9, 8.5], 1.0, 'entrance')
D([35.8, 7.0], 0.9)         # living
D([40.7, 7.0], 0.8)         # kitchen
D([38.0, 8.2], 0.7)         # bath
D([35.8, 10.2], 0.8)        # bed1
D([40.8, 10.2], 0.8)        # bed2

# ---------------- core doors ----------------
D([10.282, 9.5], 1.0)       # stair1 west -> landing1
D([11.4, 6.765], 0.9)       # elev1 south -> landing1
D([32.936, 9.5], 1.0)       # stair2 east -> landing2
D([32.431, 6.0], 0.9)       # elev2 east -> landing2

# landing labels
L([11.0, 6.0], 'corridor')
L([33.6, 3.6], 'corridor')

if __name__ == '__main__':
    spaces, assigned, probs, unl, ua = build(walls, labels, doors)
    print('targets: 0:101 1:100 2:85 3:85')
    adj, dmsgs = check_doors(walls, spaces, assigned, doors)
    connectivity(spaces, assigned, adj)
    # per-room areas
    print('room areas:')
    for i, lb in sorted(assigned.items(), key=lambda kv: (kv[1].get('unit', -1), kv[1]['type'])):
        print('  ', lb.get('unit','pub'), lb['type'], round(spaces[i].area,2))
