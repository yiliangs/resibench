import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split, polygonize

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUT = Polygon(data['outline'])
u = np.array([0.84764327, 0.53056658]); v = np.array([-u[1], u[0]])
O = np.array([6.11270324, 0.67589472])

def W(pts):
    pts = np.asarray(pts, dtype=float)
    return pts[:, 0:1] * u + pts[:, 1:2] * v + O

def L(pts):
    pts = np.asarray(pts, dtype=float) - O
    return np.stack([pts @ u, pts @ v], axis=1)

OUTL = Polygon(L(data['outline']))
core = data['cores'][0]['polygon']
COREL = Polygon(L(core['exterior']), [L(h) for h in core['holes']])

P = dict(
    F=0.30,
    a=7.73, b=10.13,
    f0=4.90,
    y1=4.90, y2=3.30,
    s_liv=5.00, s_hall=2.40, s_st0=6.40,
    s_b1=3.60, s_b2=6.15,
    log0=(2.60, 3.20),
    z1=5.30, z2=3.40,
    s_k1=12.80, s_d1=14.00, s_h1=15.20,
    s_bt1=12.40, t_st1=9.40,
    log1=(14.15, 8.20),
)

def walls_of(P):
    a,b,f0,y1,y2 = P['a'],P['b'],P['f0'],P['y1'],P['y2']
    sl,sh,sst,sb1,sb2 = P['s_liv'],P['s_hall'],P['s_st0'],P['s_b1'],P['s_b2']
    l0s,l0t = P['log0']
    z1,z2,sk,sd,sh1,sbt,tst = P['z1'],P['z2'],P['s_k1'],P['s_d1'],P['s_h1'],P['s_bt1'],P['t_st1']
    l1s,l1t = P['log1']
    TW, TI = 0.20, 0.12
    w = []
    # central / demising / core
    w.append(([(a,f0),(a,11.80)], TW))            # foyer west + core west
    w.append(([(b,0.15),(b,11.80)], TW))          # unit1 west demising + foyer east + core east
    w.append(([(a,f0),(b,f0)], TW))               # foyer south
    w.append(([(a,6.81),(b,6.81)], TW))           # core south
    w.append(([(a,0.15),(a,f0)], 0.0))            # kitchen0 | dining0 open
    # unit 0
    w.append(([(sh,y1),(a,y1)], TI))              # hall0 south
    w.append(([(sl,0.15),(sl,y1)], TI))           # living0 | kitchen0
    w.append(([(sh,y1),(sh,6.81)], TI))           # living0 | hall0
    w.append(([(sl,y2),(sst,y2)], TI))            # storeroom0 south
    w.append(([(sst,y2),(sst,y1)], TI))           # storeroom0 east
    w.append(([(0.15,6.81),(a,6.81)], TI))        # hall0 north
    w.append(([(sb1,6.81),(sb1,11.45)], TI))      # bed1 | bed2
    w.append(([(sb2,6.81),(sb2,11.80)], TI))      # bed2 | bath0
    w.append(([(l0s,-0.55),(l0s,l0t)], TI))       # loggia0 east
    w.append(([(0.15,l0t),(l0s,l0t)], TI))        # loggia0 north
    # unit 1
    w.append(([(b,z1),(sh1,z1)], TI))             # hall1 south
    w.append(([(sk,0.15),(sk,z2)], 0.0))          # kitchen1 | dining1 open
    w.append(([(b,z2),(sk,z2)], 0.0))             # kitchen1 | dining1 open (L)
    w.append(([(sd,-0.55),(sd,z1)], 0.0))         # dining1 | living1 open
    w.append(([(sh1,z1),(sh1,6.81)], TI))         # hall1 east | living1
    w.append(([(b,6.81),(17.60,6.81)], TI))       # hall1 north
    w.append(([(sbt,6.81),(sbt,tst)], TI))        # bath1 | storeroom1
    w.append(([(sd,6.81),(sd,tst)], TI))          # storeroom1 | bedroom1
    w.append(([(b,tst),(sd,tst)], TI))            # bath1/storeroom1 north
    w.append(([(l1s,l1t),(l1s,11.40)], TI))       # loggia1 west
    w.append(([(l1s,l1t),(17.60,l1t)], TI))       # loggia1 south
    return w

def labels_of(P):
    a,b,f0,y1,y2 = P['a'],P['b'],P['f0'],P['y1'],P['y2']
    sl,sh,sst,sb1,sb2 = P['s_liv'],P['s_hall'],P['s_st0'],P['s_b1'],P['s_b2']
    l0s,l0t = P['log0']
    z1,z2,sk,sd,sh1,sbt,tst = P['z1'],P['z2'],P['s_k1'],P['s_d1'],P['s_h1'],P['s_bt1'],P['t_st1']
    l1s,l1t = P['log1']
    return [
        ((1.6, 4.0), 'living', 0),
        ((6.9, 1.6), 'kitchen', 0),
        ((8.9, 2.2), 'dining', 0),
        ((1.7, 9.2), 'bedroom', 0),
        ((4.8, 9.2), 'bedroom', 0),
        ((6.9, 9.2), 'bathroom', 0),
        ((5.7, 4.1), 'storeroom', 0),
        ((6.6, 5.85), 'corridor', 0),
        ((l0s/2, l0t/2), 'balcony', 0),
        ((11.4, 1.6), 'kitchen', 1),
        ((13.4, 1.6), 'dining', 1),
        ((16.2, 2.2), 'living', 1),
        ((12.5, 6.05), 'corridor', 1),
        ((11.2, 8.0), 'bathroom', 1),
        ((13.2, 8.0), 'storeroom', 1),
        ((16.0, 7.6), 'bedroom', 1),
        (((l1s+17.4)/2, (l1t+11.2)/2), 'balcony', 1),
        ((8.9, 5.85), 'corridor', None),
    ]

def doors_of(P):
    a,b,f0,y1,y2 = P['a'],P['b'],P['f0'],P['y1'],P['y2']
    sl,sh,sst,sb1,sb2 = P['s_liv'],P['s_hall'],P['s_st0'],P['s_b1'],P['s_b2']
    l0s,l0t = P['log0']
    z1,z2,sk,sd,sh1,sbt,tst = P['z1'],P['z2'],P['s_k1'],P['s_d1'],P['s_h1'],P['s_bt1'],P['t_st1']
    l1s,l1t = P['log1']
    return [
        ((a, 5.90), 1.00, 'entrance'),
        ((b, 5.90), 1.00, 'entrance'),
        ((8.93, 6.81), 1.10, 'room'),
        ((3.80, y1), 0.85, 'room'),
        ((7.00, y1), 0.85, 'room'),
        ((5.70, y1), 0.80, 'room'),
        ((3.05, 6.81), 0.85, 'room'),
        ((4.80, 6.81), 0.85, 'room'),
        ((6.90, 6.81), 0.80, 'room'),
        ((l0s, 1.60), 0.90, 'room'),
        ((13.40, z1), 0.90, 'room'),
        ((14.60, z1), 0.90, 'room'),
        ((11.30, 6.81), 0.80, 'room'),
        ((13.20, 6.81), 0.80, 'room'),
        ((14.80, 6.81), 0.85, 'room'),
        ((l1s, 10.00), 0.90, 'room'),
    ]

def evaluate(P, verbose=True):
    walls = walls_of(P)
    inner = OUTL.buffer(-P['F'], join_style=2)
    bands = [LineString(pts).buffer(th/2, cap_style=2) for pts, th in walls if th > 0]
    solid = unary_union([COREL] + bands)
    rem = inner.difference(solid)
    faces = [g for g in (rem.geoms if rem.geom_type == 'MultiPolygon' else [rem]) if g.area > 0.02]
    zero = unary_union([LineString(pts) for pts, th in walls if th == 0])
    zlines = list(zero.geoms) if zero.geom_type == 'MultiLineString' else [zero]
    nf = []
    for g in faces:
        if g.intersects(zero):
            cells = list(polygonize(unary_union([g.exterior] + zlines)))
            keep = [c for c in cells if g.covers(c.representative_point()) and c.area > 0.02]
            nf.extend(keep if keep else [g])
        else:
            nf.append(g)
    faces = nf
    labels = labels_of(P)
    assign = {}
    problems = []
    for i, (pt, typ, un) in enumerate(labels):
        hit = [k for k, g in enumerate(faces) if g.covers(Point(pt))]
        if len(hit) != 1:
            problems.append(('label', pt, typ, un, len(hit)))
        else:
            if hit[0] in assign:
                problems.append(('double-label', pt, typ, un))
            assign[hit[0]] = (typ, un)
    areas = {}
    for k, (typ, un) in assign.items():
        areas[(typ, un)] = areas.get((typ, un), 0) + faces[k].area
    net0 = sum(a for (t, un), a in areas.items() if un == 0 and t != 'balcony')
    net1 = sum(a for (t, un), a in areas.items() if un == 1 and t != 'balcony')
    labeled = unary_union([faces[k] for k in assign])
    covered = unary_union([labeled, solid, OUTL.difference(inner)]).intersection(OUTL)
    cov = covered.area / OUTL.area
    def face_at(pt):
        for k, g in enumerate(faces):
            if g.covers(Point(pt)):
                return k
        return None
    open_pairs = set()
    for pts, th in walls:
        if th == 0:
            line = LineString(pts)
            d = np.array(line.coords[-1]) - np.array(line.coords[0]); d /= np.linalg.norm(d)
            nn = np.array([-d[1], d[0]])
            n = int(line.length / 0.05)
            for i in range(n + 1):
                p = np.array(line.interpolate(i / n, normalized=True).coords[0])
                k1 = face_at(p + 0.03 * nn); k2 = face_at(p - 0.03 * nn)
                if k1 is not None and k2 is not None and k1 != k2:
                    open_pairs.add((min(k1, k2), max(k1, k2)))
    door_edges = []
    for (pt, wid, kind) in doors_of(P):
        pt = np.array(pt)
        best = None
        for pts, th in walls:
            if th <= 0: continue
            ls = LineString(pts)
            if ls.distance(Point(pt)) < 0.02:
                seg = np.array(pts)
                dd = None
                for i in range(len(seg) - 1):
                    l = LineString([seg[i], seg[i + 1]])
                    if l.distance(Point(pt)) < 0.02:
                        dd = seg[i + 1] - seg[i]; break
                if dd is None: continue
                dd = dd / np.linalg.norm(dd)
                nn = np.array([-dd[1], dd[0]])
                off = th / 2 + 0.03
                k1 = face_at(pt + off * nn); k2 = face_at(pt - off * nn)
                best = (k1, k2, th, wid)
                break
        if best is None:
            problems.append(('door-not-on-wall', tuple(pt)))
        else:
            k1, k2, th, wid = best
            if k1 is None or k2 is None:
                if kind == 'room' and (k1 is None) != (k2 is None):
                    door_edges.append((k1 if k1 is not None else k2, len(faces), kind, wid))
                else:
                    problems.append(('door-side-missing', tuple(pt), k1, k2))
            else:
                door_edges.append((k1, k2, kind, wid))
    parent = list(range(len(faces) + 1))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(x, y):
        parent[find(x)] = find(y)
    for k1, k2 in open_pairs: union(k1, k2)
    for k1, k2, kind, wid in door_edges: union(k1, k2)
    comp = {}
    for k, (typ, un) in assign.items():
        comp.setdefault(find(k), []).append((typ, un))
    if verbose:
        for (t, un), a in sorted(areas.items(), key=lambda x: (str(x[0][1]), x[0][0])):
            print(f'  {t:10s} u{un}  {a:6.2f}')
        print(f'NET0 {net0:.2f}/82   NET1 {net1:.2f}/70   coverage {cov*100:.2f}%  faces {len(faces)} labeled {len(assign)}')
        for k, g in enumerate(faces):
            if k not in assign and g.area > 0.05:
                print('  UNLABELED face', round(g.area, 3), 'at', tuple(round(c, 2) for c in g.representative_point().coords[0]))
        for pr in problems:
            print('  PROBLEM', pr)
        for r, members in comp.items():
            print('  component:', members)
        for k1, k2, kind, wid in door_edges:
            n1 = assign.get(k1, ('CORE', None)) if k1 != len(faces) else ('CORE', None)
            n2 = assign.get(k2, ('CORE', None)) if k2 != len(faces) else ('CORE', None)
            print('  door', kind, wid, n1, '<->', n2)
    return net0, net1, cov, problems, comp

if __name__ == '__main__':
    evaluate(P)
