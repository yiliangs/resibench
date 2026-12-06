import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union, split

data = json.load(open('/home/agent/work/input.json'))
c, s = 0.9837647879137356, 0.1794626480943676
def uv(p):
    x, y = p; return (x*c - y*s, x*s + y*c)
def xy(p):
    u, v = p; return (u*c + v*s, -u*s + v*c)
OUTuv = Polygon([uv(p) for p in data['outline']])
CORESuv = []
for core in data['cores']:
    poly = core['polygon']
    if isinstance(poly, dict): poly = poly['exterior']
    CORESuv.append((core['type'], Polygon([uv(p) for p in poly])))

FAC = 0.2
walls, labels, doors = [], [], []
def W(path, t): walls.append((path, t))
def L(at, ty, unit=None): labels.append((at, ty, unit))
def D(at, w, k): doors.append((at, w, k))

# ================= public gallery (north) =================
CV = 18.39
W([(7.66, CV), (48.02, CV)], 0.15)
W([(7.66, 18.315), (7.66, 19.93)], 0.15)
W([(48.02, 18.315), (48.02, 19.95)], 0.15)
L((28.0, 19.1), 'corridor')
# stair / lift doors onto gallery
D((10.5, 18.39), 1.0, 'room')   # stair A -> gallery (north wall)
D((27.0, 18.39), 1.0, 'room')   # stair B
D((45.0, 18.39), 1.0, 'room')   # stair C

# core rings
for ty, poly in CORESuv:
    W(list(poly.buffer(0.075, join_style=2).exterior.coords), 0.15)

# ================= demising =================
W([(7.66, 10.4), (7.66, 18.39)], 0.15)
W([(48.02, 10.4), (48.02, 18.39)], 0.15)
W0, W2, W3 = 17.39, 25.625, 37.88
W([(W0, 10.4), (W0, 18.39)], 0.15)
W([(W2, 10.4), (W2, 18.39)], 0.15)
W([(W3, 10.4), (W3, 18.39)], 0.15)

# ================= UNIT 0 (1.5) =================
W([(7.735, 11.9), (W0, 11.9)], 0.1)          # loggia north wall
W([(11.905, 11.9), (11.905, 14.25)], 0.1)    # strip | kitchen (open above to living)
W([(11.905, 14.25), (W0, 14.25)], 0.1)       # living | kitchen/bath
W([(14.55, 11.9), (14.55, 14.25)], 0.1)      # kitchen | bath
W([(7.66, 15.04), (9.29, 15.04)], 0.08)      # pocket A south
L((12.0, 11.2), 'balcony', 0)
L((8.65, 15.9), 'storeroom', 0)
L((14.5, 16.3), 'living', 0)                 # open studio living (incl. strip sleeping area)
L((13.2, 13.0), 'kitchen', 0)
L((15.9, 13.0), 'bathroom', 0)
D((15.5, CV), 1.0, 'entrance')
D((13.2, 14.25), 0.8, 'room')   # living->kitchen
D((15.9, 14.25), 0.8, 'room')   # living->bath
D((13.2, 11.9), 0.8, 'room')    # kitchen->loggia
D((8.65, 15.04), 0.7, 'room')   # living->pocket

# ================= UNIT 2 (1.5 studio) =================
W([(W0, 12.2), (W2, 12.2)], 0.1)             # loggia north
W([(W0, 15.25), (21.55, 15.25)], 0.1)        # south | hall/bath
W([(19.35, 12.2), (19.35, 18.315)], 0.1)     # kitchen/bath | living/hall
W([(21.55, 15.25), (21.55, 18.315)], 0.1)    # hall | living
L((21.5, 11.4), 'balcony', 2)
L((22.5, 13.7), 'living', 2)                 # open studio living
L((18.4, 13.7), 'kitchen', 2)
L((18.4, 16.8), 'bathroom', 2)
L((20.45, 16.8), 'corridor', 2)
D((20.45, CV), 1.0, 'entrance')
D((20.45, 15.25), 0.8, 'room')  # hall->living
D((19.35, 16.8), 0.8, 'room')   # hall->bath
D((21.55, 16.8), 0.8, 'room')   # hall->living
D((19.35, 13.7), 0.8, 'room')   # living->kitchen
D((22.5, 12.2), 0.8, 'room')    # living->loggia

# ================= UNIT 3 (2.5, one bedroom) =================
W([(30.0, 11.9), (W3, 11.9)], 0.1)           # loggia north (main)
W([(25.625, 12.0), (28.0, 12.0)], 0.1)       # strip bedroom loggia
W([(28.0, 10.5), (28.0, 12.0)], 0.1)
L((26.8, 11.3), 'balcony', 3)
D((26.8, 12.0), 0.8, 'room')
W([(29.99, 10.5), (29.99, 18.315)], 0.1)     # strip bedroom/pocket | main
W([(30.0, 14.85), (33.85, 14.85)], 0.1)      # kitchen north
W([(33.85, 11.9), (33.85, 14.85)], 0.1)      # kitchen east
W([(30.0, 16.15), (34.6, 16.15)], 0.1)       # living | bath/hall
W([(32.25, 16.15), (32.25, 18.315)], 0.1)    # bath | hall
W([(34.6, 16.15), (34.6, 18.315)], 0.1)      # hall | living(east)
W([(28.345, 15.14), (29.44, 15.14)], 0.08)   # pocket B south
L((33.9, 11.2), 'balcony', 3)
L((27.8, 12.8), 'bedroom', 3)                # strip = the one bedroom
L((28.85, 15.9), 'storeroom', 3)
L((31.9, 13.3), 'kitchen', 3)
L((36.2, 16.5), 'living', 3)                 # open living
L((31.1, 17.2), 'bathroom', 3)
L((33.4, 17.2), 'corridor', 3)
D((33.4, CV), 1.0, 'entrance')
D((33.4, 16.15), 0.8, 'room')   # hall->living
D((32.25, 17.2), 0.8, 'room')   # hall->bath
D((29.99, 13.3), 0.8, 'room')   # kitchen->strip bedroom
D((31.9, 14.85), 0.8, 'room')   # living->kitchen
D((31.9, 11.9), 0.8, 'room')    # kitchen->loggia
D((28.85, 15.14), 0.7, 'room')  # bedroom->pocket B

# ================= UNIT 4 (1.5 studio) =================
W([(W3, 13.3), (43.705, 13.3)], 0.1)         # loggia north (main)
W([(43.705, 10.5), (43.705, 15.11)], 0.1)    # main/loggia | strip C
W([(43.705, 12.25), (47.945, 12.25)], 0.1)   # strip kitchen | bath/stor
W([(46.25, 10.5), (46.25, 12.25)], 0.1)      # bath | stor
W([(46.435, 15.11), (47.54, 15.11)], 0.08)   # pocket C south
L((40.8, 11.9), 'balcony', 4)
L((40.8, 16.6), 'living', 4)                 # open studio living (whole main)
L((45.9, 13.6), 'kitchen', 4)                # strip C = kitchen
L((45.0, 11.4), 'bathroom', 4)
L((47.1, 11.4), 'storeroom', 4)
L((46.95, 15.9), 'storeroom', 4)
D((39.5, CV), 1.0, 'entrance')
D((43.705, 14.0), 0.8, 'room')  # living->kitchen
D((45.0, 12.25), 0.8, 'room')   # kitchen->bath
D((47.1, 12.25), 0.7, 'room')   # kitchen->stor
D((40.8, 13.3), 0.8, 'room')    # living->loggia
D((46.95, 15.11), 0.7, 'room')  # kitchen->pocket C

# ================= UNIT 1 (3.5) left end =================
W([(-1.9, 15.05), (7.66, 15.05)], 0.1)
W([(3.0, 15.05), (3.0, 22.9)], 0.1)          # west bedrooms | east
W([(-1.9, 18.6), (3.0, 18.6)], 0.1)          # bed1 | bed2
W([(-1.9, 21.95), (0.8, 21.95)], 0.1)        # bed2 | storage
W([(0.8, 21.95), (0.8, 22.9)], 0.1)
W([(3.0, 17.35), (7.66, 17.35)], 0.1)        # kitchen/bath | hall
W([(5.45, 15.05), (5.45, 17.35)], 0.1)       # bath | kitchen
W([(3.81, 19.9), (7.66, 19.9)], 0.1)         # balcony south
W([(3.81, 19.9), (3.81, 21.9)], 0.1)         # balcony west
L((0.5, 12.8), 'living', 1)
L((4.2, 16.2), 'bathroom', 1)
L((6.5, 16.2), 'kitchen', 1)
L((0.5, 16.8), 'bedroom', 1)
L((0.5, 20.2), 'bedroom', 1)
L((-0.5, 22.4), 'storeroom', 1)
L((5.0, 18.6), 'corridor', 1)
L((5.7, 20.5), 'balcony', 1)
D((7.66, 18.6), 1.0, 'entrance')
D((6.5, 15.05), 0.8, 'room')   # living->kitchen
D((4.2, 17.35), 0.8, 'room')   # hall->bath
D((6.5, 17.35), 0.8, 'room')   # hall->kitchen
D((3.0, 18.0), 0.8, 'room')    # hall->bed1
D((3.0, 19.0), 0.8, 'room')    # hall->bed2
D((5.7, 19.9), 0.8, 'room')    # hall->balcony
D((0.0, 21.95), 0.7, 'room')   # bed2->storage

# ================= UNIT 5 (3.5) right end =================
W([(48.02, 15.05), (57.5, 15.05)], 0.1)
W([(52.5, 15.05), (52.5, 22.9)], 0.1)        # east bedrooms | west
W([(52.5, 18.6), (57.5, 18.6)], 0.1)         # bed1 | bed2
W([(54.8, 21.95), (57.5, 21.95)], 0.1)       # bed2 | storage
W([(54.8, 21.95), (54.8, 23.4)], 0.1)
W([(48.02, 17.35), (52.5, 17.35)], 0.1)      # kitchen/bath | hall
W([(50.25, 15.05), (50.25, 17.35)], 0.1)     # kitchen | bath
W([(48.02, 19.9), (51.85, 19.9)], 0.1)       # balcony south
W([(51.85, 19.9), (51.85, 21.9)], 0.1)       # balcony east
L((55.0, 12.8), 'living', 5)
L((49.1, 16.2), 'kitchen', 5)
L((51.4, 16.2), 'bathroom', 5)
L((55.0, 16.8), 'bedroom', 5)
L((55.0, 20.2), 'bedroom', 5)
L((56.1, 22.4), 'storeroom', 5)
L((52.18, 20.43), 'storeroom', 5)
L((50.2, 18.6), 'corridor', 5)
L((49.9, 20.5), 'balcony', 5)
D((48.02, 18.6), 1.0, 'entrance')
D((49.1, 15.05), 0.8, 'room')  # living->kitchen
D((49.1, 17.35), 0.8, 'room')  # hall->kitchen
D((51.4, 17.35), 0.8, 'room')  # hall->bath
D((52.5, 18.0), 0.8, 'room')   # hall->bed1
D((52.5, 19.0), 0.8, 'room')   # hall->bed2
D((49.9, 19.9), 0.8, 'room')   # hall->balcony
D((56.1, 21.95), 0.7, 'room')  # bed2->storage
D((52.5, 20.43), 0.7, 'room')  # bed2->storeroom

# ---------------- compute ----------------
inner = OUTuv.buffer(-FAC, join_style=2)
solids = [p for _, p in CORESuv]
zero = []
for path, t in walls:
    ls = LineString(path)
    if t > 0: solids.append(ls.buffer(t/2, cap_style=2, join_style=2))
    else: zero.append(ls)
pieces = inner.difference(unary_union(solids))
pieces = [pieces] if pieces.geom_type == 'Polygon' else list(pieces.geoms)
final = []
for p in pieces:
    subs = [p]
    for zl in zero:
        new = []
        for q in subs:
            if q.intersects(zl):
                try: new.extend([g for g in split(q, zl).geoms if g.area > 0.05])
                except Exception: new.append(q)
            else: new.append(q)
        subs = new
    final.extend(subs)
nets, unused = {}, []
for p in final:
    lab = None
    for at, ty, un in labels:
        if p.contains(Point(at)): lab = (ty, un); break
    if lab is None:
        unused.append((p.area, p.representative_point()))
    else:
        ty, un = lab
        print('%-10s u=%s %6.2f' % (ty, un, p.area))
        if un is not None and ty != 'balcony': nets[un] = nets.get(un, 0) + p.area
print('--- NET ---')
for un in sorted(nets):
    t = data['programme'][un]['net_area']
    print(un, round(nets[un],2), 'target', t, 'diff %+.1f%%' % (100*(nets[un]-t)/t))
tu = sum(a for a, _ in unused)
print('unused', round(tu,2), 'coverage %.2f%%' % (100*(OUTuv.area-tu)/OUTuv.area))
for a, cp in sorted(unused, reverse=True):
    if a > 0.25: print('  unused', round(a,2), (round(cp.x,2), round(cp.y,2)))

# ---------------- door / programme verification ----------------
import numpy as np
def piece_label(p):
    for at, ty, un in labels:
        if p.contains(Point(at)): return (ty, un)
    return None
lab_of = [(p, piece_label(p)) for p in final]
def room_at(pt):
    for p, lab in lab_of:
        if p.contains(Point(pt)): return lab, p
    for ty, cp in CORESuv:
        if cp.contains(Point(pt)): return (ty, None), None
    return None, None

# build wall segments list
segs = []
for path, t in walls:
    for i in range(len(path)-1):
        a, b = np.array(path[i]), np.array(path[i+1])
        segs.append((a, b, t))
print('--- DOOR CHECKS ---')
problems = []
for at, w, k in doors:
    P = np.array(at)
    # nearest wall segment
    best = None; bd = 1e9
    for a, b, t in segs:
        ab = b-a; L2 = ab@ab
        tt = 0 if L2 == 0 else max(0, min(1, (P-a)@ab/L2))
        proj = a+tt*ab; d = np.linalg.norm(P-proj)
        if d < bd: bd = d; best = (a, b, t, proj)
    a, b, t, proj = best
    if bd > t/2 + 0.02:
        problems.append(('door not on wall', at, round(bd,3))); continue
    tang = (b-a); tang = tang/np.linalg.norm(tang)
    n = np.array([-tang[1], tang[0]])
    s1 = P+n*0.4; s2 = P-n*0.4
    l1, _ = room_at(tuple(s1)); l2, _ = room_at(tuple(s2))
    if l1 is None or l2 is None:
        problems.append(('door side unlabelled', at, l1, l2)); continue
    if l1 == l2:
        problems.append(('door same space both sides', at, l1)); continue
    if k == 'entrance':
        pubs = [l for l in (l1, l2) if l[0] == 'corridor' and l[1] is None]
        units = [l for l in (l1, l2) if l[1] is not None]
        if not pubs or not units:
            problems.append(('entrance not unit<->public', at, l1, l2))
    else:
        # room door: should be same unit (or public-public for stair)
        if l1[1] != l2[1] and not (l1[1] is None and l2[1] is None):
            problems.append(('room door crosses units', at, l1, l2))
for pr in problems: print('  PROBLEM', pr)
if not problems: print('  all doors OK')

# entrance per unit
print('--- ENTRANCES ---')
ent = {}
for at, w, k in doors:
    if k != 'entrance': continue
    P = np.array(at)
    for sgn in (1, -1):
        # find unit side
        pass
    l1, _ = room_at(tuple(P+np.array([0, 0.4])))
    l2, _ = room_at(tuple(P-np.array([0, 0.4])))
    l3, _ = room_at(tuple(P+np.array([0.4, 0])))
    l4, _ = room_at(tuple(P-np.array([0.4, 0])))
    for l in (l1, l2, l3, l4):
        if l and l[1] is not None: ent.setdefault(l[1], []).append(at)
for un in range(6):
    print('  unit', un, 'entrances', ent.get(un, []))

# room counts
print('--- ROOM COUNTS (Swiss) ---')
from collections import defaultdict
cnt = defaultdict(lambda: defaultdict(int))
for p, lab in lab_of:
    if lab and lab[1] is not None:
        cnt[lab[1]][lab[0]] += 1
for un in range(6):
    cc = cnt[un]
    rooms = cc['bedroom'] + cc['living'] + 0.5*cc['kitchen']
    print('  unit', un, dict(cc), '=> %.1f rooms' % rooms, 'target', data['programme'][un]['rooms'])
print('--- MIN SIZES ---')
for p, lab in lab_of:
    if lab and lab[1] is not None:
        ty = lab[0]
        if ty == 'bedroom' and p.area < 9.5: print('  small bedroom', lab[1], round(p.area,2))
        if ty == 'living' and p.area < 11: print('  small living', lab[1], round(p.area,2))
        if ty == 'bathroom' and p.area < 3.0: print('  small bath', lab[1], round(p.area,2))

# ---------------- emit layout.json (xy, 2 decimals) ----------------
def r2(p):
    x, y = xy(p); return [round(x, 2), round(y, 2)]
def extend(path, e=0.06):
    if len(path) < 2: return path
    if path[0] == path[-1]: return path  # closed ring
    p = list(path)
    a, b = np.array(p[0]), np.array(p[1])
    d = a-b; n = np.linalg.norm(d)
    if n > 0: p[0] = tuple(a + d/n*e)
    a, b = np.array(p[-1]), np.array(p[-2])
    d = a-b; n = np.linalg.norm(d)
    if n > 0: p[-1] = tuple(a + d/n*e)
    return p
out = {
    "facade": FAC,
    "walls": [{"path": [r2(p) for p in extend(path)], "thickness": t} for path, t in walls],
    "labels": [{"at": r2(at), "type": ty, **({"unit": un} if un is not None else {})} for at, ty, un in labels],
    "doors": [{"at": r2(at), "width": w, "kind": k} for at, w, k in doors],
}
with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(out, f)
print('wrote layout.json:', len(out['walls']), 'walls,', len(out['labels']), 'labels,', len(out['doors']), 'doors')

