import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import D, OUT, CORES
from frame import to_st, to_xy
from build import Layout, report, regions, INNER, FAC
from zones import core_walls

# ---- global geometry parameters (s,t frame) ----
COR_S = 9.83      # corridor south wall centreline
COR_N = 11.33     # corridor north wall centreline
COR_W = 9.45      # corridor south end wall
COR_E = 33.60     # corridor east end wall
W12 = 16.80       # west demising 1
W23 = 31.80       # west demising 2

def global_walls():
    L = Layout()
    core_walls(L)
    L.h(COR_S, 0.5, 41.5, 0.2)
    L.h(COR_N, 14.05, 27.6, 0.2)
    L.v(COR_W, COR_S, 14.5, 0.2)
    L.wall([(COR_E, COR_S), (COR_E, 15.30), (29.60, 15.30)], 0.2)
    L.v(14.05, 11.33, 14.5, 0.2)
    L.v(W12, -0.5, COR_S, 0.2)
    L.v(W23, -0.5, COR_S, 0.2)
    return L

def get_zones():
    L = global_walls()
    lay = L.build()
    polys, free = regions(lay)
    seeds = {1:(8,5), 4:(24,5), 0:(36,5), 3:(5,16), 2:(20,16), 5:(35,17), 'cor':(15,10.6)}
    zones = {}
    for k,(s,t) in seeds.items():
        p = Point(to_xy((s,t)))
        hit = [g for g in polys if g.contains(p)]
        assert hit, (k, s, t)
        zones[k] = hit[0]
    return zones, lay

class Rooms:
    def __init__(self, zones):
        self.zones = zones
        self.rects = []   # (unit, name, type, s0,t0,s1,t1)
        self.nowall = set()  # pairs of names to merge (no wall)
        self.open = set()    # pairs of names -> zero thickness
    def add(self, unit, name, ty, s0,t0,s1,t1):
        self.rects.append((unit,name,ty,s0,t0,s1,t1))
    def merge(self, a, b):
        self.nowall.add(frozenset([a,b]))
    def openplan(self, a, b):
        self.open.add(frozenset([a,b]))
    def _rect_at(self, s, t, exclude=None):
        for unit,name,ty,s0,t0,s1,t1 in self.rects:
            if name == exclude: continue
            if s0-1e-9 <= s <= s1+1e-9 and t0-1e-9 <= t <= t1+1e-9:
                return (unit,name)
        return None
    def emit(self, L):
        EPS = 0.03
        done = set()
        acc = {}
        for unit,name,ty,s0,t0,s1,t1 in self.rects:
            z = self.zones[unit]
            edges = [('h',t0,s0,s1,-1), ('h',t1,s0,s1,1), ('v',s0,t0,t1,-1), ('v',s1,t0,t1,1)]
            for orient,c,lo,hi,side in edges:
                cuts = {lo,hi}
                for u2,n2,ty2,a0,b0,a1,b1 in self.rects:
                    if n2==name: continue
                    if orient=='h':
                        if b0-1e-9 <= c <= b1+1e-9:
                            for x in (a0,a1):
                                if lo-1e-9 < x < hi+1e-9: cuts.add(x)
                    else:
                        if a0-1e-9 <= c <= a1+1e-9:
                            for x in (b0,b1):
                                if lo-1e-9 < x < hi+1e-9: cuts.add(x)
                cuts = sorted(cuts)
                for p,q in zip(cuts[:-1],cuts[1:]):
                    if q-p < 1e-6: continue
                    m = (p+q)/2
                    if orient=='h':
                        pa = (m, c+side*EPS); pb = (m, c-side*EPS)
                        seg = [(p,c),(q,c)]
                    else:
                        pa = (c+side*EPS, m); pb = (c-side*EPS, m)
                        seg = [(c,p),(c,q)]
                    ra = self._rect_at(*pa); rb = self._rect_at(*pb)
                    na = ra[1] if ra else None; nb = rb[1] if rb else None
                    if na == name: other = rb
                    elif nb == name: other = ra
                    else: other = None
                    if other is not None:
                        if other[0] != unit:
                            continue
                        key = frozenset([name, other[1]])
                        if key in self.nowall: continue
                        th = 0.0 if key in self.open else 0.12
                    else:
                        # no rect on the other side: wall only if still inside own zone
                        po = pb if na==name else pa
                        if not z.contains(Point(to_xy(po))):
                            continue
                        th = 0.12
                    ek = (orient, round(c,4), round(p,4), round(q,4))
                    if ek in done: continue
                    done.add(ek)
                    acc.setdefault((orient, round(c,6), th), []).append((p,q))
        for (orient,c,th), ivs in acc.items():
            ivs.sort()
            merged = []
            for p,q in ivs:
                if merged and p <= merged[-1][1] + 1e-9:
                    merged[-1][1] = max(merged[-1][1], q)
                else:
                    merged.append([p,q])
            for p,q in merged:
                if q-p < 1e-6: continue
                if orient=='h':
                    L.wall([(p,c),(q,c)], th)
                else:
                    L.wall([(c,p),(c,q)], th)
    def labels(self, L, pts):
        for unit,name,pt in pts:
            r = [r for r in self.rects if r[1]==name][0]
            L.lab(pt[0], pt[1], r[2], unit if unit!='cor' else None)
