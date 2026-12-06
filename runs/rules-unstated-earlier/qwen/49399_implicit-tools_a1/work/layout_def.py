import json, numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString, box
from shapely.ops import unary_union, polygonize
from geom import L, W, OUT, CORES, D

FACADE = 0.3
T_DEMISE = 0.30
T_PART = 0.15
T_CORE = 0.20

def rect(u0, v0, u1, v1):
    return Polygon([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

def poly(pts):
    return Polygon(pts)

# ---------------- regions (local coords, edges = wall centrelines) -------------
REG = []
def R(name, unit, typ, p):
    REG.append(dict(name=name, unit=unit, type=typ, poly=p))

# ---- unit 0 (west end, wraps core A north + south)
R('living0', 0, 'living', poly([(0,11.2),(5.91,11.2),(5.91,16.86),(2.56,16.86),(2.56,17.95),(0,17.95)]))
R('bedC0', 0, 'bedroom', rect(5.91, 11.4, 9.2, 16.86))
R('kitchen0', 0, 'kitchen', rect(0, 8.6, 4.6, 11.2))
R('bedA0', 0, 'bedroom', rect(0, 4.7, 4.6, 8.6))
R('bath0', 0, 'bathroom', rect(0, 2.9, 4.6, 4.7))
R('stor0', 0, 'storeroom', rect(0, 1.2, 4.6, 2.9))
R('hall0', 0, 'corridor', rect(4.6, 0, 5.91, 11.2))
R('hall0b', 0, 'corridor', rect(5.91, 4.4, 8.6, 5.9))
R('bedB0', 0, 'bedroom', rect(8.6, 0, 11.8, 5.9))
R('bath0b', 0, 'bathroom', rect(7.2, 0, 8.6, 4.4))
R('stor0b', 0, 'storeroom', rect(5.91, 0, 7.2, 4.4))

# ---- unit 1 (east end, wraps core B north + south)
R('living1', 1, 'living', poly([(24.17,11.6),(30.17,11.6),(30.17,17.95),(27.55,17.95),(27.55,16.84),(24.17,16.84)]))
R('bedA1', 1, 'bedroom', rect(21.6, 11.4, 24.17, 16.84))
R('bath1b', 1, 'bathroom', rect(20.06, 13.6, 21.6, 16.84))
R('stor1b', 1, 'storeroom', rect(20.06, 11.4, 21.6, 13.6))
R('bedB1', 1, 'bedroom', rect(25.5, 8.8, 30.17, 11.6))
R('bedC1', 1, 'bedroom', rect(25.5, 5.6, 30.17, 8.8))
R('kitchen1', 1, 'kitchen', rect(25.5, 3.6, 30.17, 5.6))
R('bath1', 1, 'bathroom', rect(25.5, 1.2, 28.0, 3.6))
R('stor1', 1, 'storeroom', rect(28.0, 1.2, 30.17, 3.6))
R('hall1', 1, 'corridor', rect(24.17, 0, 25.5, 11.6))
R('wc1', 1, 'bathroom', rect(22.6, 0, 24.17, 3.0))
R('stor1c', 1, 'storeroom', rect(22.6, 3.0, 24.17, 5.9))

# ---- unit 2 (north middle)
R('bed1_2', 2, 'bedroom', rect(9.2, 11.4, 12.6, 16.86))
R('bed2_2', 2, 'bedroom', rect(12.6, 11.4, 16.2, 16.86))
R('living2', 2, 'living', rect(16.2, 10.25, 20.06, 16.86))
R('hall2', 2, 'corridor', poly([(10.1,10.25),(15.0,10.25),(15.0,8.45),(16.2,8.45),(16.2,11.4),(10.1,11.4)]))
R('kitchen2', 2, 'kitchen', rect(10.1, 8.45, 13.2, 10.25))
R('wc2', 2, 'bathroom', rect(13.2, 8.45, 15.0, 10.25))
R('bath2', 2, 'bathroom', rect(16.2, 8.45, 20.06, 10.25))

# ---- unit 3 (south middle)
R('living3', 3, 'living', rect(14.3, 0, 19.2, 5.9))
R('kitchen3', 3, 'kitchen', rect(11.8, 0, 14.3, 4.2))
R('stor3', 3, 'storeroom', rect(11.8, 4.2, 14.3, 5.9))
R('bed3', 3, 'bedroom', rect(19.2, 0, 22.6, 3.6))
R('bath3', 3, 'bathroom', rect(19.2, 3.6, 21.4, 5.9))
R('stor3b', 3, 'storeroom', rect(21.4, 3.6, 22.6, 5.9))

# ---- public corridor
CORR = poly([(5.91,5.90),(24.17,5.90),(24.17,9.00),(21.49,9.00),(21.49,7.47),
             (20.06,7.47),(20.06,8.45),(10.10,8.45),(10.10,7.51),(8.67,7.51),
             (8.67,9.00),(6.91,9.00),(6.91,10.14),(5.91,10.14)])
R('public', None, 'corridor', CORR)

# ---------------- doors (local coords) ----------------
DOORS = [
    # entrances
    (5.91, 6.70, 1.0, 'entrance'),   # unit0 from hall A
    (24.17, 6.70, 1.0, 'entrance'),  # unit1 from hall B
    (15.60, 8.45, 1.0, 'entrance'),  # unit2 from corridor
    (17.00, 5.90, 1.0, 'entrance'),  # unit3 from corridor
    # unit 0
    (5.10, 11.20, 0.9, 'room'),  # hall -> living
    (4.60, 9.80, 0.8, 'room'),   # hall -> kitchen
    (4.60, 7.00, 0.8, 'room'),   # hall -> bedA
    (4.60, 3.80, 0.8, 'room'),   # hall -> bath0
    (4.60, 2.00, 0.7, 'room'),   # hall -> stor0
    (5.91, 5.10, 0.9, 'room'),   # hall -> hall0b
    (8.60, 5.10, 0.9, 'room'),   # hall0b -> bedB
    (7.90, 4.40, 0.8, 'room'),   # hall0b -> bath0b
    (6.50, 4.40, 0.7, 'room'),   # hall0b -> stor0b
    (5.91, 13.00, 0.9, 'room'),  # living -> bedC
    # unit 1
    (25.00, 11.60, 0.9, 'room'),  # hall -> living
    (25.50, 10.20, 0.8, 'room'),  # hall -> bedB
    (25.50, 7.20, 0.8, 'room'),   # hall -> bedC
    (25.50, 4.60, 0.8, 'room'),   # hall -> kitchen
    (25.50, 2.40, 0.8, 'room'),   # hall -> bath
    (29.00, 3.60, 0.7, 'room'),   # kitchen -> stor
    (24.17, 13.00, 0.9, 'room'),  # living -> bedA
    (21.60, 15.00, 0.8, 'room'),  # bedA -> bath1b
    (21.60, 12.50, 0.7, 'room'),  # bedA -> stor1b
    (24.17, 1.50, 0.7, 'room'),   # hall -> wc1
    (24.17, 4.50, 0.7, 'room'),   # hall -> stor1c
    # unit 2
    (11.00, 11.40, 0.8, 'room'),  # hall -> bed1
    (13.50, 11.40, 0.8, 'room'),  # hall -> bed2
    (16.20, 10.80, 0.9, 'room'),  # hall -> living
    (11.60, 10.25, 0.8, 'room'),  # hall -> kitchen
    (14.10, 10.25, 0.7, 'room'),  # hall -> wc2
    (18.50, 10.25, 0.8, 'room'),  # living -> bath2
    # unit 3
    (14.30, 2.50, 0.9, 'room'),   # living -> kitchen
    (13.00, 4.20, 0.7, 'room'),   # kitchen -> stor3
    (19.20, 2.00, 0.9, 'room'),   # living -> bed3
    (19.20, 4.80, 0.8, 'room'),   # living -> bath3
    (22.00, 3.60, 0.7, 'room'),   # bed3 -> stor3b
]

# ---------------- wall generation ----------------
def segs_of(p):
    c = list(p.exterior.coords)
    return [(c[i], c[i+1]) for i in range(len(c)-1)]

def classify(pt):
    for r in REG:
        if r['poly'].contains(Point(pt)):
            return r['name']
    return None

def gen_walls():
    allsegs = []
    for r in REG:
        allsegs += segs_of(r['poly'])
    noded = unary_union(MultiLineString([LineString([a,b]) for a,b in allsegs]))
    ends = []
    for a,b in allsegs:
        ends.append(Point(a)); ends.append(Point(b))
    pieces = []
    for g in (noded.geoms if hasattr(noded,'geoms') else [noded]):
        c = list(g.coords)
        for i in range(len(c)-1):
            a = np.array(c[i]); b = np.array(c[i+1])
            d = b-a; Ln = np.hypot(*d)
            if Ln < 1e-9: continue
            ts = [0.0, 1.0]
            for p in ends:
                q = np.array([p.x, p.y]) - a
                t = float(q@d)/(Ln*Ln)
                if 1e-6 < t < 1-1e-6:
                    perp = abs(float(np.cross(d/Ln, q)))
                    if perp < 1e-6:
                        ts.append(t)
            ts = sorted(set(round(t,9) for t in ts))
            for j in range(len(ts)-1):
                pieces.append((a+d*ts[j], a+d*ts[j+1]))
    out = []
    for a,b in pieces:
        a = np.array(a); b = np.array(b)
        m = (a+b)/2
        if any(c.buffer(0.005).contains(Point(m)) for c in CORES):
            continue
        d = b-a
        Ln = np.hypot(*d)
        if Ln < 1e-6: continue
        n = np.array([-d[1], d[0]])/Ln
        s1 = classify(m+n*0.03); s2 = classify(m-n*0.03)
        if s1 is None or s2 is None or s1 == s2:
            continue
        r1 = next(r for r in REG if r['name']==s1)
        r2 = next(r for r in REG if r['name']==s2)
        t = T_PART if (r1['unit'] is not None and r1['unit']==r2['unit']) else T_DEMISE
        out.append((a,b,t))
    # core perimeter walls
    for c in CORES:
        for a,b in segs_of(c):
            out.append((np.array(a), np.array(b), T_CORE))
    # seal the lift/stair joints so units cannot leak into the corridor
    out.append((np.array([10.10, 7.40]), np.array([10.10, 11.50]), T_CORE))
    out.append((np.array([20.06, 7.40]), np.array([20.06, 11.48]), T_CORE))
    return merge(out)

def merge(segs):
    groups = {}
    for a,b,t in segs:
        d = b-a; Ln = np.hypot(*d)
        if Ln < 1e-9: continue
        u = d/Ln
        if u[0] < -1e-9 or (abs(u[0])<1e-9 and u[1] < 0): u = -u
        key = (round(u[0],4), round(u[1],4), round(float(np.cross(u,a)),4), round(t,3))
        ta = float(u@a); tb = float(u@b)
        groups.setdefault(key, []).append((min(ta,tb), max(ta,tb)))
    res = []
    for (ux,uy,off,t), ivs in groups.items():
        ivs.sort()
        cur = list(ivs[0])
        u = np.array([ux,uy]); n = np.array([-uy,ux])
        for s,e in ivs[1:]:
            if s <= cur[1]+1e-6:
                cur[1] = max(cur[1], e)
            else:
                res.append((u*cur[0]+n*off, u*cur[1]+n*off, t))
                cur = [s,e]
        res.append((u*cur[0]+n*off, u*cur[1]+n*off, t))
    return res

def clip_line(a, b):
    ln = LineString([a,b])
    inter = ln.intersection(OUT)
    if inter.is_empty: return None
    if inter.geom_type == 'LineString':
        return list(inter.coords)
    best = max((g for g in inter.geoms if g.geom_type=='LineString'), key=lambda g:g.length, default=None)
    return list(best.coords) if best else None

def build():
    walls = []
    for a,b,t in gen_walls():
        cl = clip_line(a,b)
        if cl is None: continue
        walls.append({'path': [[round(float(x),2), round(float(y),2)] for x,y in cl], 'thickness': t})
    labels = []
    for r in REG:
        p = r['poly'].representative_point()
        labels.append(dict(at=[p.x,p.y], type=r['type'], unit=r['unit'], name=r['name']))
    doors = [dict(at=[u,v], width=w, kind=k) for u,v,w,k in DOORS]
    return walls, labels, doors

if __name__ == '__main__':
    walls, labels, doors = build()
    print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))
    union = unary_union([r['poly'] for r in REG] + CORES)
    leftover = OUT.difference(union)
    print('uncovered plate area', round(leftover.area,3))
    for g in (leftover.geoms if hasattr(leftover,'geoms') else [leftover]):
        if g.area > 0.05:
            print('  gap', round(g.area,3), np.round(g.bounds,2))
