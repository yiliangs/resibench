import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]
FAC = 0.30

aw = math.atan2(4.12, 7.54)
ae = math.atan2(7.52, 16.11)
OW = np.array([3.57, 0.0]); OE = np.array([14.88, 5.63])
def mk(a, O):
    u = np.array([math.cos(a), math.sin(a)]); v = np.array([-math.sin(a), math.cos(a)])
    return (lambda p: np.array([ (np.array(p)-O)@u, (np.array(p)-O)@v ]),
            lambda p: O + p[0]*u + p[1]*v)
wl, wg = mk(aw, OW)
el, eg = mk(ae, OE)
def R(x): return [round(float(x[0]), 2), round(float(x[1]), 2)]

# --- stair west wall centreline expressed in W frame: u as function of v ---
SW_S = -0.025
def w_u_at(v):
    # point on E-line s=SW_S with W-v coordinate == v
    p0 = eg([SW_S, 0.0]); d = eg([SW_S, 1.0]) - p0
    dv = wl(p0 + d)[1] - wl(p0)[1]
    t = (v - wl(p0)[1]) / dv
    return wl(p0 + t*d)[0]

WALLS = []
def W(pts, t): WALLS.append(('W', pts, t))
def E(pts, t): WALLS.append(('E', pts, t))

# staircase enclosure (E)
E([[SW_S, 0.18], [SW_S, 9.32]], 0.55)
E([[2.97, 0.18], [2.97, 9.32]], 0.50)
E([[-0.025, 0.33], [2.97, 0.33]], 0.36)
E([[-0.025, 9.19], [2.97, 9.19]], 0.36)

# ---------- WEST UNIT (unit 0) ----------
W([[3.25, -0.34], [3.25, 8.80]], 0.30)   # loggia wall
W([[3.25, 4.95], [8.60, 4.95]], 0.12)    # living / bedroom
W([[8.60, -0.34], [8.60, 6.40]], 0.15)
W([[8.42, 6.20], [8.42, 8.80]], 0.40)    # duct box north band
W([[8.60, 3.55], [w_u_at(3.55), 3.55]], 0.12)   # kitchen | hall
W([[8.42, 6.25], [w_u_at(6.25), 6.25]], 0.12)   # hall | bath / landing
W([[11.10, -0.34], [11.10, 3.55]], 0.15) # kitchen | storeroom
W([[11.10, 6.25], [11.10, 8.80]], 0.20)  # bath | landing

# ---------- EAST UNIT (unit 1) ----------
E([[4.75, 0.18], [4.75, 9.32]], 0.20)
E([[2.97, 3.55], [4.75, 3.55]], 0.15)
E([[2.97, 5.90], [4.75, 5.90]], 0.15)
E([[4.75, 4.20], [12.70, 4.20]], 0.20)
E([[8.22, 5.51], [21.20, 5.51]], 0.12)
E([[8.70, 0.18], [8.70, 4.20]], 0.20)
E([[12.70, 0.18], [12.70, 9.32]], 0.15)
E([[8.22, 5.51], [8.22, 9.32]], 0.25)
E([[4.75, 7.115], [8.90, 7.115]], 0.25)
E([[17.385, 5.51], [17.385, 9.32]], 0.50)
E([[21.20, 0.20], [21.20, 9.32]], 0.30)

def band(frame, pts, t):
    f = wg if frame == 'W' else eg
    g = [f(np.array(p, dtype=float)) for p in pts]
    return LineString(g).buffer(max(t, 0.001)/2.0, cap_style=2, join_style=2)

def build(walls):
    return unary_union([band(f, p, t) for f, p, t in walls])

def rooms(walls):
    wb = build(walls)
    inner = OUT.buffer(-FAC, join_style=2)
    free = inner.difference(wb).difference(unary_union(CORES))
    polys = list(free.geoms) if hasattr(free, 'geoms') else [free]
    return sorted([p for p in polys if p.area > 0.05], key=lambda p: -p.area), wb, inner

# expected rooms: (name, type, unit, local frame, probe point)
EXPECT = [
 ('loggia0','balcony',0,'W',[1.9,4.1]),
 ('living0','living',0,'W',[6.0,2.3]),
 ('bed0','bedroom',0,'W',[6.0,6.8]),
 ('kitchen0','kitchen',0,'W',[9.85,1.6]),
 ('store0','storeroom',0,'W',[11.9,1.6]),
 ('hall0','corridor',0,'W',[10.5,4.9]),
 ('bath0','bathroom',0,'W',[9.8,7.5]),
 ('land0','corridor',None,'W',[12.1,7.5]),
 ('land1','corridor',None,'E',[3.9,4.8]),
 ('store1','storeroom',1,'E',[3.9,2.0]),
 ('bath1b','bathroom',1,'E',[3.9,7.5]),
 ('bed1a','bedroom',1,'E',[6.7,2.2]),
 ('kitchen1','kitchen',1,'E',[10.7,2.2]),
 ('corr1','corridor',1,'E',[10.0,4.9]),
 ('bath1a','bathroom',1,'E',[6.4,8.2]),
 ('bed1b','bedroom',1,'E',[11.0,7.4]),
 ('bed1c','bedroom',1,'E',[15.0,7.4]),
 ('bed1d','bedroom',1,'E',[19.2,7.4]),
 ('living1','living',1,'E',[17.0,2.9]),
 ('loggia1','balcony',1,'E',[22.3,4.7]),
]

def report():
    rs, wb, inner = rooms(WALLS)
    print('inner %.2f walls %.2f cores %.2f rooms %d total %.2f' %
          (inner.area, wb.area, unary_union(CORES).area, len(rs), sum(r.area for r in rs)))
    used = set(); tot = {0:0.0, 1:0.0}
    for name, typ, unit, fr, probe in EXPECT:
        p = Point((wg if fr=='W' else eg)(np.array(probe, dtype=float)))
        hit = [i for i, r in enumerate(rs) if r.contains(p)]
        if not hit:
            print('%-9s MISSING probe' % name); continue
        i = hit[0]
        if i in used: print('%-9s DUPLICATE with %s' % (name, i))
        used.add(i)
        r = rs[i]
        print('%-9s %-9s u%s area %6.2f  centroid W%s E%s' % (name, typ, unit, r.area, R(wl(r.centroid.coords[0])), R(el(r.centroid.coords[0]))))
        if unit is not None and typ != 'balcony': tot[unit] += r.area
    for i, r in enumerate(rs):
        if i not in used:
            print('UNASSIGNED area %.2f centroid W%s E%s' % (r.area, R(wl(r.centroid.coords[0])), R(el(r.centroid.coords[0]))))
    print('NET unit0 %.2f (73)  unit1 %.2f (143)' % (tot[0], tot[1]))
    for i, c in enumerate(CORES):
        ring = c.buffer(0.02).difference(c).difference(wb).difference(OUT.difference(inner))
        if ring.area > 0.001:
            print('core', i, D['cores'][i]['type'], 'uncovered %.4f' % ring.area, R(wl(ring.centroid.coords[0])), R(el(ring.centroid.coords[0])))
    return rs

if __name__ == '__main__':
    report()
