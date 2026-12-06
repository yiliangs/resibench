import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from frame import *

FACADE = 0.30

# ---------------- layout parameters (rotated frame) ----------------
SB = 0.10      # wall end inside south facade band of main bar
WE = 0.05      # wall end inside west facade band
COR_B = 10.92  # centreline of corridor / unit wall
COR_T = 0.16
LIV_B = 5.60   # living / kitchen+hall divide
KIT_B = 7.20   # kitchen / bathroom
SHA_B = 9.60   # bathroom / storeroom  (shaft line)
SHA_T = 0.22
HW = 1.30      # hall width

DEM = [4.19, 7.99, 11.73, 15.475, 19.21]
DEM_T = [0.30, 0.20, 0.20, 0.20, 0.20]
COR_B0 = 10.55   # corridor wall jogs south over unit 0

# unit, a0, a1, service side ('W' = service west / hall east)
STUDIOS = [
    (0, 0.25, 4.19, 'W'),
    (1, 4.19, 7.99, 'E'),
    (2, 7.99, 11.73, 'W'),
    (3, 11.73, 15.475, 'E'),
    (4, 15.475, 19.21, 'W'),
]

walls = []   # dict: pts, t, es, ee  (extend start/end to facade)
labels = []
doors = []


def W(pts, t, es=False, ee=False):
    walls.append(dict(pts=[tuple(p) for p in pts], t=t, es=es, ee=ee))


def L(p, typ, unit=None):
    labels.append(dict(at=tuple(p), type=typ, unit=unit))


def D(p, w, kind, d=(1, 0)):
    doors.append(dict(at=tuple(p), width=w, kind=kind, dir=d))


# ---------------- public corridor along the gallery ----------------
W([(WE, COR_B0), (4.19, COR_B0), (4.19, COR_B), (19.21, COR_B)], COR_T, es=True)
L((9.0, 11.65), 'corridor')

# ---------------- demising walls between studios ----------------
for a, t in zip(DEM, DEM_T):
    W([(a, SB), (a, COR_B)], t, es=True)

# ---------------- studios ----------------
for u, a0, a1, side in STUDIOS:
    if side == 'W':
        s0, s1 = a0, a1-HW
        h0, h1 = a1-HW, a1
    else:
        h0, h1 = a0, a0+HW
        s0, s1 = a0+HW, a1
    div = s1 if side == 'W' else s0
    hc = (h0+h1)/2.0
    sc = (s0+s1)/2.0
    outer = s0 if side == 'W' else s1
    to_fac = (u == 0)
    cb = COR_B0 if u == 0 else COR_B
    stc = (SHA_B+SHA_T/2.0 + cb-COR_T/2.0)/2.0
    stw = 0.60 if u == 0 else 0.70
    # living / (hall + kitchen)
    W([(h0, LIV_B), (h1, LIV_B)], 0.10)
    W([(div, LIV_B), (outer, LIV_B)], 0.0, ee=to_fac)
    # hall / service strip
    W([(div, LIV_B), (div, cb)], 0.10)
    # kitchen / bathroom
    W([(div, KIT_B), (outer, KIT_B)], 0.10, ee=to_fac)
    # bathroom / storeroom  (embeds shaft)
    W([(div, SHA_B), (outer, SHA_B)], SHA_T, ee=to_fac)
    L(((a0+a1)/2.0, 3.0), 'living', u)
    L((sc, 6.40), 'kitchen', u)
    L((sc, 8.35), 'bathroom', u)
    L((sc, stc), 'storeroom', u)
    L((hc, 8.60), 'corridor', u)
    D((hc, cb), 0.95, 'entrance', d=(1, 0))
    D((hc, LIV_B), 0.80, 'room', d=(1, 0))
    D((div, 6.40), 0.80, 'room', d=(0, 1))
    D((div, 8.35), 0.80, 'room', d=(0, 1))
    D((div, stc), stw, 'room', d=(0, 1))

# ---------------- unit 5 : east wing + strip ----------------
U5A = 19.21
STO_A = 20.40      # storeroom / hall
SHA5_B = 4.635     # shaft wall
WING_W = 21.60
HALL2_E = 22.90
LIV5_B = 3.28
KIT5_B = 1.28
BED5_B = -0.92

W([(U5A, SHA5_B), (WING_W, SHA5_B)], 0.30)                 # shaft wall / landing
W([(STO_A, SB), (STO_A, SHA5_B)], 0.10, es=True)           # storeroom | hall
W([(WING_W, KIT5_B), (WING_W, SHA5_B)], 0.10)              # hall | kitchen/living
W([(WING_W, SHA5_B), (WING_W, 7.95)], 0.20)                # landing/core | living
W([(WING_W, LIV5_B), (26.60, LIV5_B)], 0.0, ee=True)       # living | kitchen (open)
W([(WING_W, KIT5_B), (26.60, KIT5_B)], 0.10, ee=True)      # kitchen | bath/hall
W([(HALL2_E, BED5_B), (HALL2_E, KIT5_B)], 0.10)            # hall | bath
W([(WING_W, BED5_B), (26.60, BED5_B)], 0.10, ee=True)      # bedroom | bath/hall

L((20.95, 2.60), 'corridor', 5)          # hall S
L((19.85, 2.40), 'storeroom', 5)
L((24.20, 5.60), 'living', 5)
L((24.20, 2.30), 'kitchen', 5)
L((24.60, 0.20), 'bathroom', 5)
L((24.20, -3.20), 'bedroom', 5)
L((20.40, 5.70), 'corridor')             # stair landing
L((20.03, 13.54), 'corridor')            # lift landing

D((21.00, SHA5_B), 0.95, 'entrance', d=(1, 0))
D((STO_A, 3.40), 0.80, 'room', d=(0, 1))
D((WING_W, 2.30), 0.85, 'room', d=(0, 1))
D((HALL2_E, 0.20), 0.80, 'room', d=(0, 1))
D((22.35, BED5_B), 0.80, 'room', d=(1, 0))

# ---------------- emit ----------------
def build_paths():
    out = []
    for w in walls:
        pts = list(w['pts'])
        if w['es']:
            pts[0] = facade_end(pts[1], pts[0])
        if w['ee']:
            pts[-1] = facade_end(pts[-2], pts[-1])
        out.append(dict(path=[r2(to_orig(p)) for p in pts], thickness=w['t']))
    return out


def emit():
    return dict(
        facade=FACADE,
        walls=build_paths(),
        labels=[dict(at=r2(to_orig(l['at'])), type=l['type'],
                     **({} if l['unit'] is None else {'unit': l['unit']}))
                for l in labels],
        doors=[dict(at=r2(to_orig(d['at'])), width=d['width'], kind=d['kind'])
               for d in doors],
    )


# ---------------- evaluation ----------------
def evaluate(obj, verbose=True):
    fac = obj['facade']
    inner = OUT.buffer(-fac)
    solids = [CORE_U]
    zero = []
    for w in obj['walls']:
        ls = LineString(w['path'])
        if w['thickness'] > 0:
            solids.append(ls.buffer(w['thickness']/2.0, cap_style=2))
        else:
            zero.append(ls)
    free = inner.difference(unary_union(solids))
    polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    for ls in zero:
        nxt = []
        for p in polys:
            if ls.intersects(p):
                try:
                    r = split(p, ls)
                    nxt += list(r.geoms)
                except Exception:
                    nxt.append(p)
            else:
                nxt.append(p)
        polys = nxt
    polys = [p for p in polys if p.area > 1e-6]
    # assign labels
    res = []
    used = set()
    for p in polys:
        hit = None
        for i, l in enumerate(obj['labels']):
            if i in used:
                continue
            if p.contains(Point(l['at'])):
                hit = i
                break
        if hit is not None:
            used.add(hit)
            res.append((obj['labels'][hit], p))
        else:
            res.append((None, p))
    if verbose:
        tot = {}
        print('--- spaces ---')
        for l, p in sorted(res, key=lambda x: (x[0] is None, (x[0].get('unit') if x[0] else None) if x[0] and x[0].get('unit') is not None else -1, x[0]['type'] if x[0] else '')):
            if l is None:
                rc = to_rot((p.centroid.x, p.centroid.y))
                print(f'  UNLABELED area={p.area:7.2f}  rot=({rc[0]:.2f},{rc[1]:.2f})')
            else:
                u = l.get('unit')
                print(f"  unit={str(u):>4} {l['type']:<10} area={p.area:7.2f}")
                if u is not None:
                    tot[u] = tot.get(u, 0)+p.area
        print('--- unit net areas ---')
        for u in sorted(tot):
            tgt = DATA['programme'][u]['net_area']
            print(f'  unit {u}: {tot[u]:7.2f}  target {tgt}  diff {100*(tot[u]-tgt)/tgt:+6.1f}%')
        miss = [obj['labels'][i] for i in range(len(obj['labels'])) if i not in used]
        if miss:
            print('  LABELS NOT MATCHED:', miss)
    return res


if __name__ == '__main__':
    obj = emit()
    json.dump(obj, open('/home/agent/work/layout.json', 'w'), indent=1)
    evaluate(obj)
