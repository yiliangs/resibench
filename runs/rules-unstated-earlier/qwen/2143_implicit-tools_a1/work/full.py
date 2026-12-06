import macro as M
import build as B

def full(f=0.33, x12=16.6, x23b=24.6):
    W, L0, D0 = M.macro(f, x12, x23b, balc=True)
    L = [l for l in L0 if l['type'] in ('balcony', 'corridor')]
    D = list(D0)
    def w(path, t=0.12): W.append({'path': path, 'thickness': t})
    def lab(x, y, t, u): L.append({'at': [x, y], 'type': t, 'unit': u})
    def door(x, y, wd, k='room'): D.append({'at': [x, y], 'width': wd, 'kind': k})
    yS, yN, xW, xE = 2.3, 16.17, 0.0, 33.65

    # ---------------- UNIT 0 (4.5) ----------------
    w([[xW, 11.74], [7.72, 11.74]])
    w([[3.96, 11.74], [3.96, yN]])
    lab(2.0, 13.8, 'bedroom', 0); lab(5.7, 13.8, 'bedroom', 0)
    w([[3.36, 7.64], [3.36, 11.68]])
    w([[xW, 7.64], [8.6, 7.64]])
    lab(1.8, 9.7, 'bedroom', 0)
    w([[5.36, yS], [5.36, 7.64]])
    w([[5.36, 6.06], [8.6, 6.06]])
    w([[5.36, 6.06], [5.36, 7.64]], 0)
    lab(2.6, 4.9, 'living', 0); lab(6.9, 4.2, 'kitchen', 0); lab(6.9, 6.9, 'dining', 0)
    w([[3.36, 9.44], [7.72, 9.44]])
    w([[5.84, 7.64], [5.84, 9.44]])
    w([[3.36, 11.68], [7.72, 11.68]])
    lab(4.6, 10.6, 'corridor', 0); lab(4.6, 8.5, 'bathroom', 0); lab(6.8, 8.5, 'bathroom', 0)
    door(2.0, 11.74, 0.85); door(5.5, 11.74, 0.85); door(3.36, 10.5, 0.85)
    door(4.0, 7.64, 0.9); door(6.6, 7.64, 0.85); door(4.6, 9.44, 0.8); door(6.8, 9.44, 0.8)
    door(6.9, 6.06, 0.85)

    # ---------------- UNIT 1 (3.5) ----------------
    x1E = x12 - 0.1
    w([[10.63, 11.74], [x1E, 11.74]])
    w([[13.66, 11.74], [13.66, yN]])
    lab(12.1, 13.8, 'bedroom', 1); lab(15.1, 13.8, 'bedroom', 1)
    w([[13.06, yS], [13.06, 7.3]])
    w([[13.06, 6.0], [x1E, 6.0]])
    w([[13.06, 6.0], [13.06, 7.3]], 0)
    w([[8.6, 7.3], [x1E, 7.3]])
    lab(10.8, 4.9, 'living', 1); lab(14.8, 4.2, 'kitchen', 1); lab(14.8, 6.7, 'dining', 1)
    w([[12.4, 11.06], [14.5, 11.06]])
    w([[12.4, 9.13], [14.5, 9.13]])
    w([[14.5, 9.13], [14.5, 11.06]])
    w([[12.4, 9.13], [12.4, 11.06]])
    w([[10.75, 10.94], [12.3, 10.94]])
    w([[12.3, 7.3], [12.3, 8.76]])
    lab(11.85, 9.8, 'corridor', 1)
    lab(11.5, 11.4, 'corridor', 1); lab(13.4, 10.1, 'bathroom', 1)
    lab(15.5, 9.5, 'corridor', 1); lab(13.4, 11.4, 'corridor', 1)
    door(12.1, 11.74, 0.85); door(15.1, 11.74, 0.85); door(13.4, 11.06, 0.8)
    door(11.5, 7.3, 0.9); door(14.5, 7.3, 0.85); door(12.3, 8.0, 0.85); door(13.4, 9.13, 0.8)
    door(14.8, 6.0, 0.85)

    # ---------------- UNIT 2 (3.5) ----------------
    x2W = x12 + 0.1
    # north: bed1 / bath / bed2
    w([[x2W, 11.74], [23.03, 11.74]])
    w([[19.06, 11.74], [19.06, yN]])
    w([[20.66, 11.74], [20.66, yN]])
    lab(17.9, 13.8, 'bedroom', 2); lab(19.86, 14.2, 'bathroom', 2); lab(21.8, 13.8, 'bedroom', 2)
    # south living / kitchen / dining
    w([[21.06, yS], [21.06, 7.0]], 0)
    w([[21.06, 6.06], [25.99, 6.06]])
    w([[24.06, yS], [24.06, 6.06]])
    w([[x2W, 7.0], [21.9, 7.0]])
    w([[24.5, 7.0], [25.99, 7.0]])
    lab(18.8, 4.6, 'living', 2); lab(22.5, 4.2, 'kitchen', 2); lab(25.0, 4.2, 'dining', 2)
    lab(23.0, 6.55, 'corridor', 2); lab(25.2, 7.6, 'storeroom', 2)
    # middle corridor east of shaft5
    w([[19.24, 7.0], [19.24, 11.74]])
    lab(20.6, 9.5, 'corridor', 2)
    lab(18.0, 7.9, 'storeroom', 2); lab(18.0, 11.3, 'storeroom', 2)
    door(17.9, 11.74, 0.85); door(21.5, 11.74, 0.85); door(19.86, 11.74, 0.8)
    door(20.0, 7.0, 0.9); door(21.5, 7.0, 0.85); door(18.0, 7.0, 0.85)
    door(22.5, 6.06, 0.85); door(25.0, 6.06, 0.85); door(19.24, 11.3, 0.85); door(25.2, 7.0, 0.85)

    # ---------------- UNIT 3 (4.5) ----------------
    x3W = 26.09
    w([[x3W, 11.74], [xE, 11.74]])
    w([[29.6, 11.74], [29.6, yN]])
    lab(27.8, 13.8, 'bedroom', 3); lab(31.5, 13.8, 'bedroom', 3)
    w([[30.36, 7.64], [30.36, 11.74]])
    w([[29.6, 7.64], [xE, 7.64]])
    lab(31.9, 9.7, 'bedroom', 3)
    w([[29.6, yS], [29.6, 7.64]])
    w([[29.6, 6.06], [xE, 6.06]])
    w([[29.6, 6.06], [29.6, 7.64]], 0)
    lab(27.8, 4.9, 'living', 3); lab(31.5, 4.2, 'kitchen', 3); lab(31.5, 6.9, 'dining', 3)
    w([[x3W, 7.64], [29.6, 7.64]])
    w([[27.0, 7.64], [27.0, 11.0]])
    w([[27.0, 9.44], [30.36, 9.44]])
    w([[27.0, 11.0], [30.36, 11.0]])
    lab(26.5, 10.5, 'corridor', 3); lab(28.5, 11.35, 'corridor', 3)
    lab(28.7, 10.2, 'bathroom', 3); lab(28.7, 8.5, 'bathroom', 3)
    door(27.8, 11.74, 0.85); door(31.5, 11.74, 0.85); door(30.36, 10.5, 0.85)
    door(28.7, 11.0, 0.8); door(27.0, 8.5, 0.8); door(26.5, 7.64, 0.9)
    door(31.5, 7.64, 0.85); door(31.5, 6.06, 0.85)
    # tab3 dining room
    w([[27.25, 2.45], [30.83, 2.45]], 0.15)
    door(28.5, 2.45, 0.9)
    lab(29.0, 1.3, 'dining', 3)
    # public lobbies + unit1 south hall
    L.append({'at': [10.7, 9.8], 'type': 'corridor'})
    L.append({'at': [22.5, 7.9], 'type': 'corridor'})
    lab(10.5, 8.0, 'corridor', 1)
    lab(14.5, 8.2, 'corridor', 1)
    # per-unit internal partition thickness (area tuning)
    th = {0: 0.10, 1: 0.20, 2: 0.23, 3: 0.08}
    from shapely.geometry import Point
    for wl in W:
        if wl['thickness'] == 0.12:
            mx = sum(p[0] for p in wl['path'])/len(wl['path'])
            my = sum(p[1] for p in wl['path'])/len(wl['path'])
            if B.core_union.distance(Point(mx, my)) < 0.35:
                continue
            u = 0 if mx < 7.72 else 1 if mx < x12 else 2 if mx < 25.99 else 3
            wl['thickness'] = th[u]
    return W, L, D

def run(f, x12, x23b, verbose=False):
    W, L, D = full(f, x12, x23b)
    spaces, rep, ua, ov, interior, wu, ovd = B.build(W, L, D, f)
    if verbose:
        print('overlap', round(ov, 4))
        for p, a in ovd:
            if a > 0.005: print('  OV', a, p)
        for r in sorted(rep, key=lambda r: (str(r[0]), str(r[1]))):
            print(r)
    return ua, ov, rep

if __name__ == '__main__':
    import sys
    f = float(sys.argv[1]) if len(sys.argv) > 1 else 0.33
    x12 = float(sys.argv[2]) if len(sys.argv) > 2 else 16.6
    x23b = float(sys.argv[3]) if len(sys.argv) > 3 else 24.6
    ua, ov, rep = run(f, x12, x23b, verbose=True)
    print('areas', {k: round(v, 2) for k, v in sorted(ua.items())}, 'targets {0:99,1:82,2:81,3:99}')
