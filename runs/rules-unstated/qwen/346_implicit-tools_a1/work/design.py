import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split, polygonize
from shapely import affinity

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

F = 0.35          # facade
TW = 0.2          # demising / core walls
TI = 0.12         # interior partitions

# ---------------- parameters (local frame) ----------------
P = dict(
    a=7.73, b=10.13,      # core faces / demising above foyer
    f0=4.90,              # foyer south wall
    m=9.60,               # split of lower central strip
    k=6.40,               # unit0 hall north wall (t<k west zone is south band)
    h=8.60,               # unit0 bedroom band south wall
    g=3.40,               # unit0 living/kitchen divider
    q=5.20,               # unit0 bath/storage divider (s)
    j=3.60,               # unit0 bedroom divider (s)
    n=14.20,              # unit1 hall north wall (east zone)
    p=8.60,               # unit1 bedroom band south wall
    r=12.60,              # unit1 bath/storage divider (s)
    w=14.90,              # unit1 living/bedroom divider (s)
    z=3.30,               # unit1 kitchen/living divider (t)
    log0=(0.0, 2.60, 9.40, 11.60),   # s0,s1,t0,t1  (west facade loggia, unit0)
    log1=(15.40, 18.0, 9.00, 11.60), # east facade loggia, unit1
)

def build(P):
    a,b,f0,m,k,h,g,q,j,n,p,r,w,z = (P[x] for x in
        ['a','b','f0','m','k','h','g','q','j','n','p','r','w','z'])
    l0s0,l0s1,l0t0,l0t1 = P['log0']
    l1s0,l1s1,l1t0,l1t1 = P['log1']
    ct0 = 6.81
    walls = []   # (path, thickness)
    def wl(pts, th):
        walls.append((pts, th))
    # demising unit0 / central
    wl([(a,-0.9),(a,f0),(m,f0),(m,-0.9)], TW)
    # demising unit1 / central
    wl([(b,-0.9),(b,f0),(m,f0)], TW)  # note: shares (m,f0); vertical m wall already above
    # core walls (west, south, east)
    wl([(a,ct0),(a,11.75)], TW)
    wl([(a,ct0),(b,ct0)], TW)
    wl([(b,ct0),(b,11.75)], TW)
    # foyer south wall
    wl([(a,f0),(b,f0)], TW)
    # ---- unit 0 ----
    wl([(0.05,k),(a,k)], TI)              # hall north / south band  (extends into west facade)
    wl([(g,-0.9),(g,k)], TI)              # living | kitchen
    wl([(0.05,h),(q,h)], TI)              # bedrooms | bath/storage band
    wl([(j,h),(j,11.75)], TI)             # bed1 | bed2
    wl([(q,h),(q,k)], TI)                 # bath | storage
    wl([(0.05,k),(j,k)], 0.0)             # open: hall | bed2 side? no -> hall south edge zero? (placeholder removed below)
    walls.pop()  # remove placeholder
    # loggia 0 walls
    wl([(l0s1,l0t0),(l0s1,l0t1)], TI)
    wl([(l0s0,l0t0),(l0s1,l0t0)], TI)
    wl([(l0s0,l0t1),(l0s1,l0t1)], TI)
    # ---- unit 1 ----
    wl([(b,n),(18.05,n)], TI)             # hall north wall
    wl([(b,p),(18.05,p)], TI)             # bedroom band south wall
    wl([(r,p),(r,n)], TI)                 # bath | storage
    wl([(w,p),(w,11.75)], TI)             # bedroom | loggia side
    wl([(b,z),(w,z)], TI)                 # kitchen | living
    wl([(w,-0.9),(w,z)], TI)              # living west wall (lower strip east part)
    # loggia 1 walls
    wl([(l1s0,l1t0),(l1s0,l1t1)], TI)
    wl([(l1s0,l1t0),(l1s1,l1t0)], TI)
    wl([(l1s0,l1t1),(l1s1,l1t1)], TI)
    return walls

def faces_of(walls, facade=F):
    inner = OUTL.buffer(-facade, join_style=2)
    cuts = [COREL.exterior]
    for pts, th in walls:
        if th > 0:
            cuts.append(LineString(pts).buffer(th/2, cap_style=2))
    solid = unary_union([COREL] + [c for c in cuts if not isinstance(c, LineString)])
    rem = inner.difference(solid)
    polys = [g for g in (rem.geoms if rem.geom_type=='MultiPolygon' else [rem]) if g.area > 0.05]
    return polys, inner

def label_faces(polys, labels):
    out = []
    for pt, typ, unit in labels:
        hit = [i for i,g in enumerate(polys) if g.covers(Point(pt))]
        out.append((pt,typ,unit,hit))
    return out

def make_labels(P):
    a,b,f0,m,k,h,g,q,j,n,p,r,w,z = (P[x] for x in
        ['a','b','f0','m','k','h','g','q','j','n','p','r','w','z'])
    l0s0,l0s1,l0t0,l0t1 = P['log0']
    l1s0,l1s1,l1t0,l1t1 = P['log1']
    lab = [
        (( (0.05+g)/2, (0.0+h)/2 ), 'living', 0),
        (( (g+a)/2, (0.0+k)/2 ), 'kitchen', 0),
        (( (a+m)/2, (0.0+f0)/2 ), 'dining', 0),
        (( (0.05+j)/2, (h+11.6)/2 ), 'bedroom', 0),
        (( (j+q)/2, (h+11.6)/2 ), 'bedroom', 0),
        (( (q+a)/2, (h+k)/2 ), 'bathroom', 0),
        (( (q+a)/2, (k+ (h+k)/2 )/2 ), 'storeroom', 0),  # fixed below
        (( (j+a)/2, (k+h)/2 ), 'corridor', 0),
        (( (l0s0+l0s1)/2, (l0t0+l0t1)/2 ), 'balcony', 0),
        (( (b+m)/2, (0.0+f0)/2 ), 'kitchen', 1),
        (( (m+w)/2, (0.0+f0)/2 ), 'dining', 1),
        (( (w+18.0)/2, (0.0+z)/2 ), 'living', 1),
        (( (b+18.0)/2, (z+n)/2 ), 'corridor', 1),
        (( (b+r)/2, (p+n)/2 ), 'bathroom', 1),
        (( (r+w)/2, (p+n)/2 ), 'storeroom', 1),
        (( (w+18.0)/2, (p+11.6)/2 ), 'bedroom', 1),
        (( (l1s0+l1s1)/2, (l1t0+l1t1)/2 ), 'balcony', 1),
        (( (a+b)/2, (f0+6.81)/2 ), 'corridor', None),
    ]
    # storeroom0 between k and h, s q..a
    lab[6] = (((q+a)/2, (k+h)/2 - 0.0), 'storeroom', 0)
    # hall0 must differ from storeroom0: hall0 s j..q? adjust: hall0 s j..a, t k..h minus storage q..a
    lab[7] = (((j+q)/2, (k+h)/2), 'corridor', 0)
    return lab

def make_doors(P):
    a,b,f0,m,k,h,g,q,j,n,p,r,w,z = (P[x] for x in
        ['a','b','f0','m','k','h','g','q','j','n','p','r','w','z'])
    l0s0,l0s1,l0t0,l0t1 = P['log0']
    l1s0,l1s1,l1t0,l1t1 = P['log1']
    D = [
        ((a, 5.9), 1.0, 'entrance'),   # foyer -> unit0 hall
        ((b, 5.9), 1.0, 'entrance'),   # foyer -> unit1 hall
        ((8.93, 6.81), 1.1, 'room'),   # stair -> foyer
        ((2.0, k), 0.85, 'room'),      # hall0 -> living
        ((5.0, k), 0.85, 'room'),      # hall0 -> kitchen
        ((m, 2.5), 0.9, 'room'),       # dining0 -> dining1? no: opening in demising m? remove
    ]
    D.pop()
    D += [
        ((1.8, h), 0.85, 'room'),      # bath band? hall0->bed1 via t=h wall s<j
        ((4.4, h), 0.85, 'room'),      # hall0 -> bed2
        ((5.8, k), 0.8, 'room'),       # placeholder
    ]
    D.pop()
    D += [
        ((q, 7.9), 0.8, 'room'),       # hall0 -> bathroom  (wall s=q, t k..h)
        ((q, 6.9), 0.8, 'room'),       # hall0 -> storeroom -- same wall two doors? storage t k..? fix below
        ((l0s1, 10.5), 0.9, 'room'),   # bed1 -> loggia0
        ((m, 2.5), 1.2, 'room'),       # dining0 | dining1 open? demising! remove
    ]
    D.pop()
    D += [
        ((11.0, n), 0.85, 'room'),     # hall1 -> bathroom
        ((13.4, n), 0.85, 'room'),     # hall1 -> storeroom
        ((16.0, p), 0.85, 'room'),     # hall1 -> bedroom1
        ((16.2, z), 0.9, 'room'),      # hall1 -> living1
        ((13.0, z), 1.2, 'room'),      # kitchen1 -> dining1? wall t=z spans b..w ; dining1 t<f0<z -> no
    ]
    D.pop()
    D += [
        ((l1s0, 10.3), 0.9, 'room'),   # bedroom1 -> loggia1
        ((w, 1.6), 1.2, 'room'),       # dining1 -> living1 (wall s=w t<z)
    ]
    return D

def run(P, verbose=True):
    walls = build(P)
    polys, inner = faces_of(walls)
    labels = make_labels(P)
    lf = label_faces(polys, labels)
    areas = {}
    ok = True
    for (pt,typ,unit,hit) in lf:
        if len(hit)!=1:
            print('LABEL PROBLEM', pt, typ, unit, hit); ok=False; continue
        areas[(typ,unit)] = polys[hit[0]].area
    net0 = sum(a for (t,un),a in areas.items() if un==0 and t!='balcony')
    net1 = sum(a for (t,un),a in areas.items() if un==1 and t!='balcony')
    labeled = unary_union([polys[h[0]] for (_,_,_,h) in lf if len(h)==1])
    wallbands = unary_union([LineString(pts).buffer(th/2, cap_style=2) for pts,th in walls if th>0])
    covered = unary_union([labeled, wallbands, COREL, OUTL.difference(inner)])
    cov = covered.intersection(OUTL).area / OUTL.area
    if verbose:
        for (t,un),a in sorted(areas.items(), key=lambda x:(str(x[0][1]),x[0][0])):
            print(f'  {t:10s} unit={un}  {a:6.2f}')
        print(f'NET unit0 {net0:.2f} (target 82)   unit1 {net1:.2f} (target 70)')
        print(f'coverage {cov*100:.2f}%   faces={len(polys)}')
        unl = [g.area for g in polys if not any(len(h)==1 and polys[h[0]].equals(g) for (_,_,_,h) in lf)]
        print('unlabeled face areas:', [round(x,2) for x in unl])
    return net0, net1, cov, ok

if __name__ == '__main__':
    run(P)
