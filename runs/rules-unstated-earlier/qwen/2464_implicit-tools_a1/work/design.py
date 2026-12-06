import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.affinity import rotate
from shapely.ops import polygonize, unary_union
from analyze import inp, out

TH = 24.5
def to_orig(g):
    return rotate(g, TH, origin=(0,0))
def to_rot(g):
    return rotate(g, -TH, origin=(0,0))

ro = to_rot(out)
cores_rot = [(c['type'], to_rot(Polygon(c['polygon']))) for c in inp['cores']]

FAC = 0.3
# nominal outline lines (rotated frame)
XW = 6.55    # top bar west facade
XT = 14.7    # top facade (y)
XE = 31.3    # top bar east facade
YBAR = 8.66  # top bar underside west of leg
XLW = 9.6    # leg west
YLB = -2.9   # leg bottom
XSW = 13.0   # strip west / south block west
YB = -5.9    # bottom facade
XSE = 25.0   # south strip east
XEE = 28.28  # east strip east facade
# core cluster
CXW = 16.1; CXE = 21.82; CYB = 3.07; CYT = 8.7
STAIR_OPEN = (17.38, 18.68)

def build(p):
    walls = []  # (path, thickness) in rotated frame
    labels = [] # (x,y,type,unit)
    doors = []  # (x,y,width,kind)
    def W(path, t): walls.append((path, t))
    def L(x,y,t,u=None): labels.append((x,y,t,u))
    def D(x,y,w,k): doors.append((x,y,w,k))

    yb = p['yb']          # demising jog y
    corrW = p['corrW']    # corridor west x = CXW
    corrE = p['corrE']    # corridor east x = CXE
    corrT = p['corrT']    # corridor top y (14.7 -> full landing hall)
    # ---- public corridor / landing hall ----
    # west wall x=CXW from CYT..corrT ; east wall x=CXE ; south wall y=CYT with stair opening
    W([(CXW, CYT-0.1), (CXW, corrT)], 0.2)
    W([(CXE, CYT-0.1), (CXE, corrT)], 0.2)
    if corrT < XT-0.01:
        W([(CXW, corrT), (CXE, corrT)], 0.15)
    # south wall segments at y=CYT (over core tops), stair open
    W([(CXW-0.1, CYT), (STAIR_OPEN[0], CYT)], 0.15)
    W([(STAIR_OPEN[1], CYT), (CXE+0.1, CYT)], 0.15)
    L((CXW+CXE)/2, (CYT+corrT)/2, 'corridor')
    # elevator door (elevator top ~8.57, wall at CYT=8.7)
    D(19.6, CYT, 0.9, 'room')
    # unit entrances
    D(CXW, p['e0y'], 1.0, 'entrance')
    D(CXE, p['e1y'], 1.0, 'entrance')

    # ---- demising wall unit0/unit1 ----
    jx = p.get('jx', CXW)
    W([(CXW, CYT), (CXW, CYB)], 0.2)
    if jx > CXW + 0.01:
        W([(CXW, CYB), (jx, CYB)], 0.2)
        W([(jx, CYB), (jx, yb)], 0.2)
        W([(jx, yb), (XEE+0.1, yb)], 0.2)
        L((CXW+jx)/2, (yb+CYB)/2, 'storeroom', 0)
    else:
        W([(CXW, CYB), (CXW, yb)], 0.2)
        W([(CXW, yb), (XEE+0.1, yb)], 0.2)
    # core bottom wall for unit1 middle zone (y=CYB, x CXW..CXE)
    W([(CXW-0.1, CYB), (CXE+0.1, CYB)], 0.15)
    # core east wall x=CXE from CYB..CYT (unit1 east strip vs cores)
    W([(CXE, CYB-0.1), (CXE, CYT+0.1)], 0.15)

    # ================= UNIT 0 (west + south) =================
    hb = p['hb']  # hall band top y (=10.2)
    # hall band south edge y=YBAR: over leg bedC top (XLW..XSW) and column bath top (h2..CXW);
    # leave XSW..h2 open so hall2 connects up into hall band
    W([(XLW-0.1, YBAR), (XSW, YBAR)], 0.12)
    W([(p['h2'], YBAR), (CXW, YBAR)], 0.12)
    # hall band north wall y=hb (x XW..CXW) with doors to top bar rooms
    W([(XW-0.1, hb), (CXW, hb)], 0.12)
    # top bar partitions
    lg = p['lg0']  # loggia east x
    a0 = p['a0']   # bedA east x
    W([(lg, hb), (lg, XT+0.1)], 0.12)
    W([(a0, hb), (a0, XT+0.1)], 0.12)
    L((XW+lg)/2, (hb+XT)/2, 'balcony', 0)
    L((lg+a0)/2, (hb+XT)/2, 'bedroom', 0)
    L((a0+CXW)/2, (hb+XT)/2, 'bedroom', 0)
    L((XW+CXW)/2, (YBAR+hb)/2, 'corridor', 0)
    D((XW+lg)/2, hb, 0.9, 'room')   # loggia
    D((lg+a0)/2, hb, 0.85, 'room')  # bedA
    D((a0+CXW)/2, hb, 0.85, 'room') # bedB
    # leg partitions (x XLW..XSW), horizontal at c0,d0
    c0 = p['c0']; d0 = p['d0']
    W([(XLW-0.1, c0), (XSW, c0)], 0.12)
    W([(XLW-0.1, d0), (XSW, d0)], 0.12)
    # leg east wall x=XSW from YLB..YBAR (doors to hall2)
    W([(XSW, YLB-0.1), (XSW, YBAR)], 0.12)
    L((XLW+XSW)/2, (c0+YBAR)/2, 'bedroom', 0)   # C
    L((XLW+XSW)/2, (d0+c0)/2, 'bedroom', 0)     # D
    L((XLW+XSW)/2, (YLB+d0)/2, 'dining', 0)
    D(XSW, (c0+YBAR)/2, 0.85, 'room')
    D(XSW, (d0+c0)/2, 0.85, 'room')
    D(XSW, (YLB+d0)/2, 0.85, 'room')
    # strip: hall2 x XSW..h2 ; column h2..CXW
    h2 = p['h2']
    W([(h2, yb), (h2, YBAR)], 0.12)
    # column partitions
    b0 = p['b0']; s0 = p['s0']; w0 = p['w0']
    W([(h2, b0), (CXW, b0)], 0.12)
    W([(h2, s0), (CXW, s0)], 0.12)
    W([(h2, w0), (CXW, w0)], 0.12)
    L((XSW+h2)/2, (yb+YBAR)/2, 'corridor', 0)  # hall2
    L((h2+CXW)/2, (b0+YBAR)/2, 'bathroom', 0)
    L((h2+CXW)/2, (s0+b0)/2, 'storeroom', 0)
    L((h2+CXW)/2, (w0+s0)/2, 'bathroom', 0)  # WC
    L((h2+CXW)/2, (yb+w0)/2, 'storeroom', 0)
    D(h2, (b0+YBAR)/2, 0.8, 'room')
    D(h2, (s0+b0)/2, 0.75, 'room')
    D(h2, (w0+s0)/2, 0.75, 'room')
    D(h2, (yb+w0)/2, 0.75, 'room')
    # south strip: kitchen x XSW..k0 , living k0..XSE (open), y YB..yb
    k0 = p['k0']
    W([(k0, YB-0.1), (k0, yb)], 0.0)
    # wall between hall2/column bottom and kitchen at y=yb (x XSW..CXW), door at hall2
    W([(XSW, yb), (CXW, yb)], 0.12)
    L((XSW+k0)/2, (YB+yb)/2, 'kitchen', 0)
    L((k0+XSE)/2, (YB+yb)/2, 'living', 0)
    D((XSW+h2)/2, yb, 0.9, 'room')  # hall2 -> kitchen
    # lower east pocket x XSE..XEE y YLB..yb merges into living (open east extension)

    # ================= UNIT 1 (east + middle) =================
    hb1 = p['hb1']
    # hall band y CYT..hb1, x CXE..h1e
    h1e = p['h1e']
    W([(CXE, hb1), (h1e, hb1)], 0.12)
    W([(h1e, CYT), (h1e, hb1)], 0.12)
    # hall band south wall y=CYT x CXE..XEE (faces east strip) with door to vestibule
    W([(CXE, CYT), (XEE+0.1, CYT)], 0.12)
    L((CXE+h1e)/2, (CYT+hb1)/2, 'corridor', 1)
    # top bar rooms y hb1..XT : kitchen CXE..k1, bedD k1..d1, living d1..XE (living extends down to CYT)
    k1 = p['k1']; d1 = p['d1']
    W([(k1, hb1), (k1, XT+0.1)], 0.12)
    W([(d1, hb1), (d1, XT+0.1)], 0.12)
    W([(d1, CYT), (d1, hb1)], 0.12)  # living west wall lower part
    L((CXE+k1)/2, (hb1+XT)/2, 'kitchen', 1)
    L((k1+d1)/2, (hb1+XT)/2, 'bedroom', 1)
    L((d1+XE)/2, (CYT+XT)/2, 'living', 1)
    D((CXE+k1)/2, hb1, 0.85, 'room')
    D((k1+d1)/2, hb1, 0.85, 'room')
    D(d1, (CYT+hb1)/2, 0.9, 'room')  # living from hall band
    # east strip: east column ec..XEE (bedrooms), west column CXE..ec
    ec = p['ec']
    e0 = p['e0']; e1 = p['e1']
    W([(ec, yb), (ec, CYT)], 0.12)
    W([(ec, e0), (XEE+0.1, e0)], 0.12)
    W([(ec, e1), (XEE+0.1, e1)], 0.12)
    L((ec+XEE)/2, (e0+CYT)/2, 'bedroom', 1)  # A
    L((ec+XEE)/2, (e1+e0)/2, 'bedroom', 1)   # B
    L((ec+XEE)/2, (YLB+e1)/2, 'bedroom', 1)  # C (south window y=YLB for x>XSE)
    D(ec, (e0+CYT)/2, 0.85, 'room')
    D(ec, (e1+e0)/2, 0.85, 'room')
    D(ec, (YLB+e1)/2, 0.85, 'room')
    # west column vestibule/hall + wet ; middle zone
    v0 = p['v0']  # vestibule bottom y
    W([(CXE, v0), (ec, v0)], 0.12)
    L((CXE+ec)/2, (v0+CYT)/2, 'corridor', 1)  # vestibule
    D((CXE+ec)/2, CYT, 0.9, 'room')  # hall band -> vestibule
    # middle zone x jx..CXE y yb..CYB : bath, WC, storage, hall2
    mw = jx
    m0 = p['m0']  # split x
    m1 = p['m1']  # split y
    W([(m0, yb), (m0, CYB)], 0.12)
    W([(mw, m1), (CXE, m1)], 0.12)
    W([(CXE, m1), (CXE, CYB)], 0.12)
    L((mw+m0)/2, (m1+CYB)/2, 'bathroom', 1)
    L((mw+m0)/2, (yb+m1)/2, 'bathroom', 1)  # WC
    L((m0+CXE)/2, (m1+CYB)/2, 'storeroom', 1)
    L((m0+CXE)/2, (yb+m1)/2, 'corridor', 1)  # hall2 unit1
    D(m0, (m1+CYB)/2, 0.8, 'room')
    D(m0, (yb+m1)/2, 0.75, 'room')
    D((m0+CXE)/2, m1, 0.8, 'room')  # hall2 -> storage
    # west column below vestibule: x CXE..ec y yb..v0 -> storeroom + connect hall2
    w1 = p['w1']
    W([(CXE, w1), (ec, w1)], 0.12)
    L((CXE+ec)/2, (w1+v0)/2, 'storeroom', 1)
    L((CXE+ec)/2, (yb+w1)/2, 'corridor', 1)  # passage linking hall2 & vestibule
    D((CXE+ec)/2, v0, 0.85, 'room')
    D((CXE+ec)/2, w1, 0.8, 'room')
    # opening between middle hall2 (x m0..CXE) and west passage (x CXE..ec) at x=CXE y yb..w1
    # demising? no both unit1 -> leave open (no wall) but core east wall only CYB..CYT. below CYB x=CXE open.
    return walls, labels, doors

def evaluate(walls, labels, doors, verbose=True):
    wp = []
    zero = []
    for path, t in walls:
        ls = LineString(path)
        if t <= 0:
            zero.append(ls)
        else:
            wp.append(ls.buffer(t/2, cap_style=2, join_style=2))
    corepolys = [g for _, g in cores_rot]
    facade = ro.difference(ro.buffer(-FAC))
    blockers = unary_union(wp + corepolys + [facade])
    free = ro.difference(blockers)
    network = unary_union([free.boundary] + zero)
    faces = [g for g in polygonize(network) if g.area >= 0.05 and free.covers(g.representative_point())]
    res = []
    unit_area = {}
    faces_info = []
    for f in faces:
        lab = None
        for (x,y,t,u) in labels:
            if f.covers(Point(x,y)):
                lab = (t,u); break
        faces_info.append((f, lab))
        if lab:
            t,u = lab
            if t != 'balcony' and u is not None:
                unit_area[u] = unit_area.get(u,0)+f.area
            res.append((t,u,round(f.area,2)))
    # door connectivity graph
    import itertools
    n = len(faces_info)
    adj = {i:set() for i in range(n)}
    # open-plan zero-thickness dividers connect the faces they separate
    for zl in zero:
        touch = [i for i,(f,lab) in enumerate(faces_info) if f.boundary.distance(zl) < 0.02]
        for a,b in itertools.combinations(touch,2):
            adj[a].add(b); adj[b].add(a)
    door_ok = []
    for (x,y,w,k) in doors:
        pt = Point(x,y)
        near = [i for i,(f,lab) in enumerate(faces_info) if f.boundary.distance(pt) < 0.21]
        for a,b in itertools.combinations(near,2):
            adj[a].add(b); adj[b].add(a)
        door_ok.append((k, len(near)))
    # reachability from public corridor
    pub = [i for i,(f,lab) in enumerate(faces_info) if lab==('corridor',None)]
    seen=set(pub); stack=list(pub)
    while stack:
        c=stack.pop()
        for nb in adj[c]:
            if nb not in seen: seen.add(nb); stack.append(nb)
    unreachable = [(faces_info[i][1], round(faces_info[i][0].area,2)) for i in range(n) if i not in seen and faces_info[i][1]]
    if verbose:
        for t,u,a in sorted(res, key=lambda r:(str(r[1]),r[0])):
            print(f'  unit {u} {t:10s} {a}')
        print('UNIT NET:', {k:round(v,2) for k,v in unit_area.items()})
        print('unlabeled faces:', sorted([round(f.area,2) for f,lab in faces_info if lab is None], reverse=True)[:15])
        print('doors with <2 adjacent faces:', [d for d in door_ok if d[1]<2])
        print('unreachable labeled spaces:', unreachable)
    return unit_area, faces_info, blockers

if __name__ == '__main__':
    import sys
    FAC = float(sys.argv[1]) if len(sys.argv)>1 else 0.45
    globals()['FAC'] = FAC
    p = dict(yb=-2.1, corrW=16.1, corrE=21.82, corrT=14.7, e0y=9.45, e1y=9.45,
             hb=10.2, lg0=10.8, a0=13.4, c0=4.7, d0=0.8, h2=14.3, b0=6.1, s0=4.3, w0=2.5,
             k0=16.5, hb1=10.2, h1e=27.5, k1=24.5, d1=27.5, ec=24.9, e0=5.2, e1=1.6,
             v0=6.5, m0=19.0, m1=0.6, w1=4.0)
    w,l,d = build(p)
    print('facade', FAC, 'walls', len(w), 'labels', len(l), 'doors', len(d))
    evaluate(w,l,d)
