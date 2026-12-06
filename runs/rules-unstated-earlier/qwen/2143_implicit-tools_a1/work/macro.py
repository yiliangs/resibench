import build as B
from shapely.geometry import Point

# tab x-ranges (rotated frame), south edge ~2.3
TABS = [(2.71, 6.28), (11.69, 15.28), (18.28, 21.87), (27.25, 30.83)]

def macro(f=0.4, x12=15.6, x23b=23.6, balc=True):
    W, L, D = [], [], []
    def w(path, t=0.2): W.append({'path': path, 'thickness': t})
    def lab(x, y, t, u=None):
        d = {'at': [x, y], 'type': t}
        if u is not None: d['unit'] = u
        L.append(d)
    def door(x, y, wd, k): D.append({'at': [x, y], 'width': wd, 'kind': k})

    # unit0 east boundary
    w([[7.72, 16.17], [7.72, 10.82], [8.15, 10.82], [8.15, 8.28], [8.6, 8.28], [8.6, 2.3]])
    w([[8.15, 8.76], [10.05, 8.76]])
    w([[8.15, 8.28], [9.12, 8.28]])
    w([[9.12, 8.28], [9.12, 8.76]])
    # lobby W
    w([[10.05, 8.86], [10.05, 10.82]])
    w([[10.05, 10.82], [11.3, 10.82]])
    w([[11.3, 8.86], [11.3, 10.82]])
    w([[10.05, 8.86], [11.3, 8.86]])
    door(10.05, 9.7, 1.0, 'room')
    door(10.3, 10.82, 1.0, 'room')
    w([[10.63, 10.82], [10.63, 16.17]])
    door(10.63, 11.5, 1.0, 'entrance')
    door(7.72, 11.5, 1.0, 'entrance')
    # shafts 1 + 2west ring
    w([[12.40, 8.67], [15.39, 8.67]], 0.12)
    w([[12.40, 9.07], [15.39, 9.07]], 0.12)
    w([[12.40, 8.67], [12.40, 9.07]], 0.12)
    w([[15.39, 8.67], [15.39, 8.82]], 0.12)
    # unit1|unit2 jog around shaft2 east
    w([[x12, 2.3], [x12, 8.82]])
    w([[x12, 8.82], [16.92, 8.82]], 0.12)
    w([[16.92, 8.82], [16.92, 9.06]])
    w([[16.92, 9.06], [x12, 9.06]], 0.12)
    w([[x12, 9.06], [x12, 16.17]])
    # unit2 along stair13 west (upper) - west of core face 23.13
    w([[23.03, 11.6], [23.03, 16.17]])
    # lobby E
    w([[21.9, 7.0], [24.5, 7.0]])
    w([[24.5, 7.0], [24.5, 8.83]])
    w([[23.71, 8.73], [24.5, 8.73]])
    w([[23.71, 10.72], [25.32, 10.72]])
    w([[23.03, 8.83], [23.03, 11.6]])
    w([[23.03, 8.83], [23.71, 8.83]])
    w([[21.9, 11.6], [23.03, 11.6]])
    w([[21.9, 7.0], [21.9, 11.6]])
    door(24.1, 8.73, 1.0, 'room')
    door(23.03, 11.1, 1.0, 'room')
    door(21.9, 10.8, 1.0, 'entrance')
    # unit2|unit3 straight along stair13 east face
    w([[25.99, 2.3], [25.99, 16.17]])
    door(25.99, 11.5, 1.0, 'entrance')
    # unit2 side: ring shaft6+shaft9 block, wall elev4 east/north
    w([[24.52, 8.24], [25.69, 8.24]], 0.12)
    w([[24.52, 8.61], [25.39, 8.61]], 0.12)
    w([[24.52, 8.24], [24.52, 8.61]], 0.12)
    w([[25.39, 8.61], [25.39, 10.7]], 0.12)
    w([[25.69, 8.24], [25.69, 10.7]], 0.12)
    w([[25.39, 10.7], [25.69, 10.7]], 0.12)
    w([[25.32, 8.83], [25.32, 10.62]])
    w([[23.71, 10.72], [25.32, 10.72]])
    # shaft5 ring (unit2)
    w([[17.06, 8.70], [17.06, 10.96]], 0.12)
    w([[17.06, 8.70], [17.38, 8.70]], 0.12)
    w([[17.38, 8.70], [17.38, 10.50]], 0.12)
    w([[17.38, 10.50], [19.16, 10.50]], 0.12)
    w([[19.16, 10.50], [19.16, 10.96]], 0.12)
    w([[17.06, 10.96], [19.16, 10.96]], 0.12)
    # shafts 0,12 ring (unit0)
    w([[6.70, 12.25], [7.60, 12.25]], 0.12)
    w([[6.70, 12.65], [7.60, 12.65]], 0.12)
    w([[6.70, 12.25], [6.70, 12.65]], 0.12)
    w([[7.60, 12.25], [7.60, 12.65]], 0.12)
    w([[7.32, 15.08], [7.60, 15.08]], 0.12)
    w([[7.32, 15.08], [7.32, 15.87]], 0.12)
    w([[7.60, 15.08], [7.60, 15.87]], 0.12)
    # shafts 8,10 ring (unit3)
    w([[26.09, 12.22], [26.99, 12.22]], 0.12)
    w([[26.09, 12.62], [26.99, 12.62]], 0.12)
    w([[26.09, 12.22], [26.09, 12.62]], 0.12)
    w([[26.99, 12.22], [26.99, 12.62]], 0.12)
    w([[26.09, 15.04], [26.37, 15.04]], 0.12)
    w([[26.09, 15.04], [26.09, 15.87]], 0.12)
    w([[26.37, 15.04], [26.37, 15.87]], 0.12)

    # balconies (loggias) in tabs
    if balc:
        for i, (a, b) in enumerate(TABS):
            if i == 3:
                continue
            w([[a, 2.45], [b, 2.45]], 0.15)
            door((a+b)/2, 2.45, 0.9, 'room')
            lab((a+b)/2, 1.3, 'balcony', i)

    lab(3.8, 9.0, 'living', 0)
    lab(12.0, 5.0, 'living', 1)
    lab(13.5, 13.0, 'bedroom', 1)
    lab(19.0, 5.0, 'living', 2)
    lab(19.5, 13.0, 'bedroom', 2)
    lab(29.5, 9.0, 'living', 3)
    return W, L, D

def run(f, x12, x23b, balc=True, verbose=False):
    W, L, D = macro(f, x12, x23b, balc)
    spaces, rep, ua, ov, interior, wu, ovd = B.build(W, L, D, f)
    if verbose:
        print('core overlap', round(ov, 4))
        for p, a in ovd:
            if a > 0.005: print('  OVERLAP', a, p)
        unl = [(round(r[1], 2), tuple(round(c, 2) for c in r[2])) for r in rep if r[0] == 'UNLABELED' and r[1] > 0.05]
        print('unlabeled>0.05', unl)
    return ua, ov

if __name__ == '__main__':
    import sys
    f = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
    x12 = float(sys.argv[2]) if len(sys.argv) > 2 else 15.6
    x23b = float(sys.argv[3]) if len(sys.argv) > 3 else 23.6
    ua, ov = run(f, x12, x23b, verbose=True)
    print('f', f, 'x12', x12, 'x23b', x23b, 'overlap', round(ov, 3))
    print('areas', {k: round(v, 2) for k, v in sorted(ua.items())}, 'targets {0:99,1:82,2:81,3:99}')
