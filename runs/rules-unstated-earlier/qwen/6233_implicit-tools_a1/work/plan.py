import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from geom import (OUTLINE, CORES, outline, cores, core_union, st_to_xy, xy_to_st,
                  rect_st, AX, AY, BX, BY)

FAC = 0.3
INTERIOR = outline.buffer(-FAC, join_style=2)

P = dict(
    tW=16.2, tE=17.6,
    S0=12.2, E2=15.7, S1=41.2, N5=44.4, HALL_E=41.2,
)

def corridor_rects(p):
    tW, tE = p['tW'], p['tE']
    return [
        (1.2, 9.25, tW, 18.13),
        (9.25, 10.75, tW, tE),
        (10.75, 31.67, tW, tE),
        (31.67, 33.17, tW, 25.4),
        (33.17, 37.86, 18.37, 20.17),
        (37.86, p['N5'], 18.37, 20.17),
        (37.86, p['HALL_E'], 20.17, 25.4),
    ]

def rooms(p):
    tW, tE = p['tW'], p['tE']
    S0, E2, S1, N5 = p['S0'], p['E2'], p['S1'], p['N5']
    R = []
    def add(unit, typ, rects, key=None, open_to=None):
        R.append(dict(unit=unit, type=typ, rects=rects, key=key or f"{unit}:{typ}",
                      open_to=open_to or []))
    # unit 0 (3.5)
    add(0,'living',   [(-0.7,3.92,5.0,10.8)], '0:liv')
    add(0,'kitchen',  [(-0.7,1.7,10.8,16.2)], '0:kit')
    add(0,'bathroom', [(1.7,3.92,10.8,13.7)], '0:bath')
    add(0,'corridor', [(1.7,3.92,13.7,16.2),(3.92,S0,15.0,16.2)], '0:hall')
    add(0,'bedroom',  [(3.92,8.1,10.0,15.0),(3.92,4.22,7.44,11.4)], '0:b1')
    add(0,'bedroom',  [(8.1,11.7,10.0,15.0)], '0:b2')
    add(0,'storeroom',[(11.7,S0,10.0,15.0)], '0:st')
    # unit 4 (3.5)
    add(4,'living',   [(S0,18.0,10.0,16.2)], '4:liv', ['4:kit'])
    add(4,'kitchen',  [(18.0,20.8,10.0,16.2)], '4:kit', ['4:liv'])
    add(4,'corridor', [(20.8,33.17,15.0,16.2)], '4:hall')
    add(4,'bedroom',  [(20.8,25.0,10.0,15.0)], '4:b1')
    add(4,'bedroom',  [(25.0,29.2,10.0,15.0)], '4:b2')
    add(4,'bathroom', [(29.2,31.6,10.0,15.0)], '4:bath')
    add(4,'storeroom',[(31.6,33.17,10.0,15.0)], '4:st')
    # unit 1 (2.5)
    add(1,'living',   [(33.17,36.8,10.0,18.37)], '1:liv', ['1:kit'])
    add(1,'kitchen',  [(36.8,38.6,10.0,14.6)], '1:kit', ['1:liv'])
    add(1,'bedroom',  [(38.6,S1,10.0,15.8)], '1:b1')
    add(1,'bathroom', [(36.8,38.6,14.6,17.2)], '1:bath')
    add(1,'corridor', [(36.8,S1,17.2,18.37),(38.6,S1,15.8,17.2)], '1:hall')
    # unit 5 (4.5)
    add(5,'bedroom',  [(S1,N5,10.0,17.2)], '5:bW')
    add(5,'corridor', [(S1,N5,17.2,18.37),(N5,47.0,17.5,20.5),(S1,N5,20.17,20.5)], '5:hall')
    add(5,'corridor', [(S1,N5,20.5,25.4)], '5:bE')
    add(5,'bathroom', [(N5,47.0,14.4,17.5)], '5:bath')
    add(5,'storeroom',[(N5,47.0,10.0,14.4)], '5:st')
    add(5,'bedroom',  [(N5,47.0,20.5,25.4)], '5:b3')
    add(5,'living',   [(47.0,51.6,10.0,17.5)], '5:liv', ['5:kit'])
    add(5,'kitchen',  [(47.0,50.82,17.5,20.5)], '5:kit', ['5:liv'])
    add(5,'bedroom',  [(47.0,50.82,20.5,25.4)], '5:b2')
    # unit 2 (4.5)
    add(2,'living',   [(-0.7,4.14,24.0,32.0)], '2:liv', ['2:kit'])
    add(2,'kitchen',  [(-0.7,4.14,20.77,24.0)], '2:kit', ['2:liv'])
    add(2,'corridor', [(4.14,E2,20.77,22.0),(9.25,10.75,17.6,20.77)], '2:hall')
    add(2,'bedroom',  [(4.14,9.25,22.0,25.4)], '2:b1')
    add(2,'bathroom', [(10.75,13.0,17.6,20.77)], '2:bath')
    add(2,'storeroom',[(13.0,E2,17.6,20.77)], '2:st')
    add(2,'bedroom',  [(9.25,12.6,22.0,25.4)], '2:b2')
    add(2,'bedroom',  [(12.6,E2,22.0,25.4)], '2:b3')
    # unit 3 (4.5)
    add(3,'living',   [(E2,21.5,19.6,25.4)], '3:liv', ['3:kit'])
    add(3,'kitchen',  [(21.5,24.0,19.6,25.4)], '3:kit', ['3:liv'])
    add(3,'bedroom',  [(24.0,26.8,19.6,25.4)], '3:b1')
    add(3,'bedroom',  [(26.8,29.4,19.6,25.4)], '3:b2')
    add(3,'bedroom',  [(29.4,31.67,19.6,25.4)], '3:b3')
    add(3,'bathroom', [(26.2,29.4,17.6,18.6)], '3:bath')
    add(3,'storeroom',[(22.0,24.0,17.6,18.6)], '3:st')
    add(3,'corridor', [(E2,31.67,18.6,19.6),(E2,22.0,17.6,18.6),(24.0,26.2,17.6,18.6),(29.4,31.67,17.6,18.6)], '3:hall')
    return R

def doors(p):
    tW, tE = p['tW'], p['tE']
    S0, E2, S1 = p['S0'], p['E2'], p['S1']
    D = []
    def d(s,t,w,k): D.append(dict(st=(s,t), width=w, kind=k))
    # entrances
    d(6.0,tW,1.0,'entrance')   # unit0
    d(22.5,tW,1.0,'entrance')  # unit4
    d(40.4,18.37,1.0,'entrance') # unit1
    d(43.2,18.37,1.0,'entrance') # unit5
    d(10.0,tE,1.0,'entrance')  # unit2
    d(18.0,tE,1.0,'entrance')  # unit3
    # unit0 rooms
    d(0.5,10.8,0.8,'room'); d(1.7,15.0,0.8,'room'); d(2.8,13.7,0.8,'room')
    d(6.0,15.0,0.8,'room'); d(9.9,15.0,0.8,'room'); d(12.1,15.0,0.8,'room')
    # unit4
    d(20.8,15.6,0.8,'room'); d(22.9,15.0,0.8,'room'); d(27.1,15.0,0.8,'room')
    d(30.4,15.0,0.8,'room'); d(32.4,15.0,0.8,'room')
    # unit1
    d(36.8,17.8,0.8,'room'); d(38.0,17.2,0.8,'room'); d(40.4,15.8,0.8,'room')
    # unit5
    d(43.2,17.2,0.8,'room'); d(43.2,20.5,0.8,'room'); d(45.9,17.5,0.8,'room')
    d(45.9,20.5,0.8,'room'); d(47.0,19.0,0.8,'room'); d(47.0,13.0,0.8,'room')
    d(48.9,20.5,0.8,'room')
    # unit2
    d(4.14,21.4,0.8,'room'); d(6.7,22.0,0.8,'room'); d(10.9,22.0,0.8,'room')
    d(14.3,22.0,0.8,'room'); d(11.9,20.77,0.8,'room'); d(14.6,20.77,0.8,'room')
    # unit3
    d(19.0,19.6,0.8,'room'); d(22.7,19.6,0.8,'room'); d(25.4,19.6,0.8,'room')
    d(28.1,19.6,0.8,'room'); d(30.5,19.6,0.8,'room'); d(28.2,18.6,0.8,'room')
    d(23.0,18.6,0.8,'room')
    return D

# ---------------- wall generation ----------------
def classify(pt, rooms_, corr):
    x, y = st_to_xy(*pt)
    q = Point(x, y)
    if not INTERIOR.contains(q):
        return ('out', None)
    for c in cores:
        if c.contains(q):
            return ('core', None)
    for r in rooms_:
        for rc in r['rects']:
            if rect_st(*rc).contains(q):
                return ('room', r['key'])
    for rc in corr:
        if rect_st(*rc).contains(q):
            return ('corr', None)
    return ('free', None)

def gen_walls(p):
    R = rooms(p)
    corr = corridor_rects(p)
    key2room = {r['key']: r for r in R}
    segs = {}
    def add_seg(orient, coord, a, b, th):
        if b - a < 0.02: return
        segs.setdefault((orient, round(coord,4), th), []).append((a,b))
    def pair_th(cA, cB):
        if cA==cB: return None
        kinds = {cA[0], cB[0]}
        if 'out' in kinds or 'free' in kinds: return None
        if kinds=={'corr','core'}: return None
        if cA[0]=='room' and cB[0]=='room':
            uA = key2room[cA[1]]['unit']; uB = key2room[cB[1]]['unit']
            if uA==uB:
                return 0.0 if (cB[1] in key2room[cA[1]]['open_to']) else 0.12
            return 0.2
        if kinds=={'room','corr'}: return 0.2
        if kinds=={'room','core'}: return 0.15
        return None
    core_s = set(); core_t = set()
    for c in cores:
        rings = [c.exterior] + list(c.interiors)
        for ring in rings:
            for q in ring.coords:
                s,t = xy_to_st(*q)
                core_s.add(round(s,6)); core_t.add(round(t,6))
    all_rects = [rc for r in R for rc in r['rects']] + list(corr)
    for r in R:
        for (s0,s1,t0,t1) in r['rects']:
            edges = [ ('h', s0, t0, t1, (-1,0)), ('h', s1, t0, t1, (1,0)),
                      ('v', t0, s0, s1, (0,-1)), ('v', t1, s0, s1, (0,1)) ]
            for orient, coord, a, b, nrm in edges:
                bps = {a, b}
                for (rs0,rs1,rt0,rt1) in all_rects:
                    for v in ((rt0,rt1) if orient=='h' else (rs0,rs1)):
                        if a-1e-9 < v < b+1e-9: bps.add(v)
                for v in (core_t if orient=='h' else core_s):
                    if a-1e-9 < v < b+1e-9: bps.add(v)
                bps = sorted(bps)
                runs = []
                for i in range(len(bps)-1):
                    mid = (bps[i]+bps[i+1])/2
                    if orient=='h':
                        pA = (coord + nrm[0]*0.04, mid + nrm[1]*0.04)
                        pB = (coord - nrm[0]*0.04, mid - nrm[1]*0.04)
                    else:
                        pA = (mid + nrm[0]*0.04, coord + nrm[1]*0.04)
                        pB = (mid - nrm[0]*0.04, coord - nrm[1]*0.04)
                    cA = classify(pA, R, corr); cB = classify(pB, R, corr)
                    th = pair_th(cA, cB)
                    shift = 0.0
                    if th==0.15:
                        shift = th/2 if cA[0]=='room' else -th/2
                    seg = (th, shift)
                    aa = bps[i]; bb = bps[i+1]
                    if runs and runs[-1][0]==seg:
                        runs[-1][2] = bb
                    else:
                        runs.append([seg, aa, bb])
                for (th, shift), aa, bb in runs:
                    if th is None: continue
                    if orient=='h':
                        add_seg(orient, coord + nrm[0]*shift, aa, bb, th)
                    else:
                        add_seg(orient, coord + nrm[1]*shift, aa, bb, th)
    walls = []
    for (orient, coord, th), ivs in segs.items():
        ivs.sort()
        merged = []
        for a,b in ivs:
            if merged and a <= merged[-1][1] + 0.005:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a,b])
        for a,b in merged:
            pts = [(coord,a),(coord,b)] if orient=='h' else [(a,coord),(b,coord)]
            walls.append((pts, th))
    return walls, R, corr

def trim_wall(pts):
    line = LineString([st_to_xy(*q) for q in pts])
    region = INTERIOR.buffer(0.16, join_style=2)
    inter = line.intersection(region)
    if inter.is_empty: return None
    if inter.geom_type=='LineString':
        return [xy_to_st(*c) for c in inter.coords]
    if inter.geom_type=='MultiLineString':
        longest = max(inter.geoms, key=lambda g:g.length)
        return [xy_to_st(*c) for c in longest.coords]
    return None

def extend_pts(pts, e=0.06):
    pts = list(pts)
    if len(pts)<2: return pts
    (s0,t0),(s1,t1) = pts[0], pts[1]
    d = math.hypot(s1-s0,t1-t0)
    if d>0:
        pts[0] = (s0-(s1-s0)/d*e, t0-(t1-t0)/d*e)
    (s0,t0),(s1,t1) = pts[-2], pts[-1]
    d = math.hypot(s1-s0,t1-t0)
    if d>0:
        pts[-1] = (s1+(s1-s0)/d*e, t1+(t1-t0)/d*e)
    return pts

def build(p):
    walls_st, R, corr = gen_walls(p)
    walls = []
    for pts, th in walls_st:
        t = trim_wall(pts)
        if t is None: continue
        if th>0: t = extend_pts(t, 0.06)
        xy = [[round(v,2) for v in st_to_xy(*q)] for q in t]
        clean = [xy[0]]
        for q in xy[1:]:
            if q!=clean[-1]: clean.append(q)
        if len(clean)>=2:
            walls.append({"path": clean, "thickness": th})
    fillers = [ ([( -0.67,16.18),(-0.67,20.77)], 0.06),
                ([(34.975,21.76),(34.975,23.92)], 0.17) ]
    for pts, th in fillers:
        xy = [[round(v,2) for v in st_to_xy(*q)] for q in pts]
        walls.append({"path": xy, "thickness": th})
    return walls, R, corr

def labels_and_doors(p, R, free=None):
    if free is None: free = INTERIOR
    labels = []
    for r in R:
        u = unary_union([rect_st(*rc) for rc in r['rects']]).intersection(free)
        pt = u.representative_point()
        lab = {"at":[round(pt.x,2),round(pt.y,2)], "type": r['type'], "unit": r['unit']}
        labels.append((r['key'], lab))
    corr = corridor_rects(p)
    cu = unary_union([rect_st(*rc) for rc in corr]).intersection(free)
    pt = cu.representative_point()
    labels.append(('corr', {"at":[round(pt.x,2),round(pt.y,2)], "type":"corridor"}))
    dout = []
    for dd in doors(p):
        x,y = st_to_xy(*dd['st'])
        dout.append({"at":[round(x,2),round(y,2)], "width":dd['width'], "kind":dd['kind']})
    return labels, dout

if __name__=='__main__':
    w,R,c = build(P)
    print("walls:", len(w))
