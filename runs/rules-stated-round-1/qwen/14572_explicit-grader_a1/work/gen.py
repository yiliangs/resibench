import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.affinity import rotate
from shapely import get_coordinates

TH = 4.4  # degrees; design frame -> original frame rotation
D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]
FACADE = 0.35

def to_orig(g):
    return rotate(g, TH, origin=(0, 0))

def R(x0, y0, x1, y1):
    return box(x0, y0, x1, y1)

# ---------------- design (rotated frame) ----------------
# spaces: (key, unit, type, polygon)
S = []
def add(key, unit, typ, poly):
    S.append((key, unit, typ, poly))

# public corridor pieces (one space)
corr = unary_union([
    R(7.8, 7.5, 13.0, 8.94),    # south band
    R(7.8, 8.94, 9.39, 13.5),   # west leg
    R(9.39, 10.41, 13.85, 13.5),# lift lobby
    R(13.0, 13.5, 17.79, 14.9), # north band
    R(16.38, 10.38, 17.79, 13.5),# east leg
])
add('corr', None, 'corridor', corr)

# unit 4 : west column, 4.5 rooms
add('u4_living', 4, 'living',   R(1.72, 0.25, 7.8, 5.5))
add('u4_kitchen',4, 'kitchen',  R(1.72, 5.5, 4.2, 8.5))
add('u4_bath2',  4, 'bathroom', R(4.2, 5.5, 6.3, 8.5))
add('u4_hall',   4, 'corridor', R(6.3, 5.5, 7.8, 17.0))
add('u4_bedA',   4, 'bedroom',  R(1.72, 8.5, 6.3, 12.0))
add('u4_bedB',   4, 'bedroom',  R(1.72, 12.0, 6.3, 15.5))
add('u4_bedC',   4, 'bedroom',  R(1.72, 15.5, 6.3, 18.7))
add('u4_bath1',  4, 'bathroom', R(6.3, 17.0, 7.8, 18.7))

# unit 3 : middle south, 3.5 rooms
add('u3_bedA',   3, 'bedroom',  R(7.8, 0.25, 11.0, 4.75))
add('u3_living', 3, 'living',   R(11.0, 0.25, 15.0, 4.75))
add('u3_bedB',   3, 'bedroom',  R(15.0, 0.25, 17.79, 4.75))
add('u3_kitchen',3, 'kitchen',  R(7.8, 4.75, 11.0, 7.5))
add('u3_hall',   3, 'corridor', unary_union([R(11.0,4.75,13.5,7.5), R(13.0,7.5,13.5,8.94)]))
add('u3_bath',   3, 'bathroom', R(13.5, 4.75, 15.5, 8.94))
add('u3_wc',     3, 'bathroom', R(15.5, 7.5, 17.79, 8.94))
add('u3_store',  3, 'storeroom',R(15.5, 4.75, 17.79, 7.5))

# unit 0 : middle north, 2.5 rooms
add('u0_hall',   0, 'corridor', R(7.8, 13.5, 10.8, 14.6))
add('u0_bed',    0, 'bedroom',  R(7.8, 14.6, 10.8, 18.7))
add('u0_living', 0, 'living',   unary_union([R(10.8,13.5,13.0,18.7), R(13.0,14.9,15.2,18.7)]))
add('u0_bath',   0, 'bathroom', R(15.2, 14.9, 17.79, 16.4))
add('u0_kitchen',0, 'kitchen',  R(15.2, 16.4, 17.79, 18.7))
add('u0_store',  0, 'storeroom',R(15.2, 18.7, 17.79, 20.5))
add('u0_balc',   0, 'balcony',  R(7.8, 18.7, 15.2, 20.5))

# unit 1 : east north, 2.5 rooms
add('u1_bath',   1, 'bathroom', R(17.79, 11.9, 19.6, 13.4))
add('u1_hall',   1, 'corridor', R(17.79, 13.4, 19.6, 15.4))
add('u1_kitchen',1, 'kitchen',  R(17.79, 15.4, 19.6, 18.7))
add('u1_living', 1, 'living',   R(19.6, 11.9, 25.6, 16.0))
add('u1_bed',    1, 'bedroom',  R(19.6, 16.0, 25.6, 18.7))
add('u1_balc',   1, 'balcony',  R(17.79, 18.7, 19.65, 20.5))

# unit 2 : east south, 3.5 rooms
add('u2_living', 2, 'living',   R(17.79, 8.0, 25.6, 11.9))
add('u2_hall',   2, 'corridor', unary_union([R(17.79,2.0,19.0,8.0), R(19.0,5.2,25.6,6.4)]))
add('u2_kitchen',2, 'kitchen',  R(19.0, 6.4, 22.0, 8.0))
add('u2_bath',   2, 'bathroom', R(22.0, 6.4, 25.6, 8.0))
add('u2_bedA',   2, 'bedroom',  R(19.0, 0.25, 22.6, 5.2))
add('u2_bedB',   2, 'bedroom',  R(22.6, 0.25, 25.6, 5.2))
add('u2_store',  2, 'storeroom',R(17.79, 0.25, 19.0, 2.0))

# label points (rotated frame)
LABELS = {
 'corr': (8.6, 11.5),
 'u4_living': (4.0, 2.8), 'u4_kitchen': (2.9, 7.0), 'u4_bath2': (5.2, 7.0),
 'u4_hall': (7.05, 11.0), 'u4_bedA': (3.8, 10.2), 'u4_bedB': (3.8, 13.7),
 'u4_bedC': (3.8, 17.0), 'u4_bath1': (7.05, 17.9),
 'u3_bedA': (9.4, 2.5), 'u3_living': (13.0, 2.5), 'u3_bedB': (16.4, 2.5),
 'u3_kitchen': (9.4, 6.1), 'u3_hall': (12.2, 6.1), 'u3_bath': (14.5, 6.5),
 'u3_wc': (16.6, 8.2), 'u3_store': (16.6, 6.1),
 'u0_hall': (9.3, 14.05), 'u0_bed': (9.3, 16.6), 'u0_living': (11.9, 16.5), 'u0_bath': (16.5, 15.6),
 'u0_kitchen': (16.5, 17.5), 'u0_store': (16.5, 19.6), 'u0_balc': (11.5, 19.6),
 'u1_bath': (18.7, 12.6), 'u1_hall': (18.7, 14.4), 'u1_kitchen': (18.7, 17.0),
 'u1_living': (22.5, 13.9), 'u1_bed': (22.5, 17.4), 'u1_balc': (18.7, 19.6),
 'u2_living': (22.0, 9.9), 'u2_hall': (18.4, 6.8), 'u2_kitchen': (20.5, 7.2),
 'u2_bath': (23.8, 7.2), 'u2_bedA': (20.8, 2.7), 'u2_bedB': (24.1, 2.7),
 'u2_store': (18.4, 1.1),
}

# doors: (point, width, kind) in rotated frame
DOORS = [
 ((7.8, 10.5), 1.0, 'entrance'),   # unit 4
 ((12.0, 7.5), 1.0, 'entrance'),   # unit 3
 ((8.6, 13.5), 1.0, 'entrance'),   # unit 0
 ((17.79, 14.2), 1.0, 'entrance'), # unit 1
 ((17.79, 11.0), 1.0, 'entrance'), # unit 2
 # unit 4
 ((7.05, 5.5), 0.9, 'room'), ((6.3, 6.7), 0.8, 'room'), ((3.0, 5.5), 0.9, 'room'),
 ((6.3, 10.2), 0.8, 'room'), ((6.3, 13.7), 0.8, 'room'), ((6.3, 16.2), 0.8, 'room'),
 ((7.05, 17.0), 0.8, 'room'),
 # unit 3
 ((12.2, 4.75), 0.9, 'room'), ((11.0, 6.1), 0.8, 'room'), ((13.5, 6.1), 0.8, 'room'),
 ((11.0, 2.5), 0.8, 'room'), ((15.0, 2.5), 0.8, 'room'), ((16.6, 4.75), 0.8, 'room'),
 ((15.5, 8.2), 0.8, 'room'),
 # unit 0
 ((9.3, 14.6), 0.8, 'room'), ((10.8, 14.05), 0.9, 'room'), ((15.2, 15.6), 0.8, 'room'), ((15.2, 17.5), 0.8, 'room'),
 ((12.0, 18.7), 1.2, 'room'), ((16.5, 18.7), 0.8, 'room'),
 # unit 1
 ((19.6, 14.4), 0.9, 'room'), ((22.5, 16.0), 0.8, 'room'), ((18.7, 15.4), 0.8, 'room'),
 ((18.7, 13.4), 0.8, 'room'), ((18.7, 18.7), 1.0, 'room'),
 # unit 2
 ((18.4, 8.0), 1.0, 'room'), ((19.0, 3.5), 0.8, 'room'), ((24.0, 5.2), 0.8, 'room'),
 ((20.5, 6.4), 0.8, 'room'), ((23.8, 6.4), 0.8, 'room'), ((18.4, 2.0), 0.8, 'room'),
]

# ---------------- wall generation ----------------
interior = OUT.buffer(-FACADE, join_style=2)
interior_r = rotate(interior, -TH, origin=(0,0))
cores_r = [rotate(c, -TH, origin=(0,0)) for c in CORES]

spaces = []
for key, unit, typ, poly in S:
    p = poly
    for c in cores_r:
        p = p.difference(c)
    spaces.append((key, unit, typ, p))

def thickness(u1, t1, u2, t2):
    if u1 is None or u2 is None:
        return 0.12          # corridor vs unit
    if u1 != u2:
        return 0.25
    if t1 == 'balcony' or t2 == 'balcony':
        return 0.15
    if u1 in (1, 2):
        return 0.2
    return 0.1

def classify(pt):
    for key, unit, typ, p in spaces:
        if p.contains(pt):
            return ('space', key, unit, typ)
    for i, c in enumerate(cores_r):
        if c.contains(pt):
            return ('core', i, None, None)
    if not interior_r.contains(pt):
        return ('facade', None, None, None)
    for i, c in enumerate(cores_r):
        if c.distance(pt) < 0.12:
            return ('core', i, None, None)
    return ('gap', None, None, None)

# boundaries used to split edges where the neighbour changes
split_lines = [sp.boundary for _,_,_,sp in spaces] + [c.boundary for c in cores_r] + [interior_r.boundary]

segs = {}
gaps = []
for key, unit, typ, p in spaces:
    polys = list(p.geoms) if p.geom_type == 'MultiPolygon' else [p]
    for pp in polys:
        rings = [pp.exterior] + list(pp.interiors)
        for ring in rings:
            cs = list(ring.coords)
            for a, b in zip(cs, cs[1:]):
                L = math.hypot(b[0]-a[0], b[1]-a[1])
                if L < 0.05:
                    continue
                dx, dy = (b[0]-a[0])/L, (b[1]-a[1])/L
                nx, ny = dy, -dx
                if pp.contains(Point((a[0]+b[0])/2+nx*0.04, (a[1]+b[1])/2+ny*0.04)):
                    nx, ny = -nx, -ny
                seg = LineString([a,b])
                ts = {0.0, 1.0}
                for sl in split_lines:
                    inter = seg.intersection(sl)
                    if inter.is_empty: continue
                    pts = []
                    if inter.geom_type == 'Point': pts=[inter]
                    elif inter.geom_type == 'MultiPoint': pts=list(inter.geoms)
                    elif inter.geom_type in ('LineString','MultiLineString'):
                        gg = [inter] if inter.geom_type=='LineString' else list(inter.geoms)
                        for g in gg: pts += [Point(c) for c in g.coords]
                    for q in pts:
                        t = ((q.x-a[0])*dx + (q.y-a[1])*dy)/L
                        if 0.001 < t < 0.999: ts.add(t)
                ts = sorted(ts)
                for t0, t1 in zip(ts, ts[1:]):
                    if (t1-t0)*L < 0.04: continue
                    tm = (t0+t1)/2
                    mx, my = a[0]+dx*L*tm, a[1]+dy*L*tm
                    other = classify(Point(mx+nx*0.04, my+ny*0.04))
                    pa = (a[0]+dx*L*t0, a[1]+dy*L*t0)
                    pb = (a[0]+dx*L*t1, a[1]+dy*L*t1)
                    if other[0] == 'facade':
                        continue
                    if other[0] == 'gap':
                        gaps.append((key, tuple(round(v,2) for v in pa), tuple(round(v,2) for v in pb)))
                        continue
                    if other[0] == 'core':
                        if unit is None:
                            continue   # public corridor meets the core openly
                        t = 0.2
                    else:
                        okey, ounit, otyp = other[1], other[2], other[3]
                        if okey == key: continue
                        t = thickness(unit, typ, ounit, otyp)
                    k = tuple(sorted([(round(pa[0],3),round(pa[1],3)), (round(pb[0],3),round(pb[1],3))]))
                    segs[k] = max(segs.get(k, 0), t)

# merge collinear touching segments with same thickness
def merge(segs):
    items = [(k[0], k[1], t) for k, t in segs.items()]
    changed = True
    while changed:
        changed = False
        out = []
        used = [False]*len(items)
        for i in range(len(items)):
            if used[i]: continue
            t = items[i][2]
            for j in range(i+1, len(items)):
                if used[j]: continue
                a, b = items[i][0], items[i][1]
                c, d, t2 = items[j]
                if abs(t2-t) > 1e-9: continue
                # collinear?
                def coll(p, q, r):
                    return abs((q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])) < 1e-6
                if not (coll(a,b,c) and coll(a,b,d)): continue
                pts = [a,b,c,d]
                # check touching/overlap
                line = LineString([a,b])
                l2 = LineString([c,d])
                if line.distance(l2) > 1e-6: continue
                # project onto direction
                dx, dy = b[0]-a[0], b[1]-a[1]
                n = math.hypot(dx,dy); dx,dy = dx/n, dy/n
                proj = sorted([( (p[0]-a[0])*dx + (p[1]-a[1])*dy, p) for p in pts])
                a2, b2 = proj[0][1], proj[-1][1]
                items[i] = (a2, b2, t)
                used[j] = True
                changed = True
            out.append(items[i])
        items = out
    return items

walls_r = merge(segs)

# extend wall ends that face open floor / facade so they reach into the facade band
def in_space_or_core(p):
    for key, unit, typ, sp in spaces:
        if sp.contains(p):
            return True
    for c in cores_r:
        if c.contains(p):
            return True
    return False

OUT_r = rotate(OUT, -TH, origin=(0,0))
centrelines = [LineString([a, b]) for a, b, t in walls_r]
ext_walls = []
for wi, (a, b, t) in enumerate(walls_r):
    a = list(a); b = list(b)
    own = centrelines[wi]
    for end in (0, 1):
        e = a if end == 0 else b
        o = b if end == 0 else a
        dx, dy = e[0]-o[0], e[1]-o[1]
        n = math.hypot(dx, dy); dx, dy = dx/n, dy/n
        hit = None
        for k in range(1, 31):
            dd = k*0.02
            q = Point(e[0]+dx*dd, e[1]+dy*dd)
            if in_space_or_core(q):
                break
            if not interior_r.contains(q):
                hit = dd
                break
        if hit is None:
            # close the corner: advance to the centreline of the wall ahead, no further
            ep = Point(e)
            others = [(cl, tt) for k, (cl, tt) in enumerate(zip(centrelines, [w[2] for w in walls_r])) if k != wi]
            dd = t/2
            at = [tt for cl, tt in others if cl.distance(ep) <= 0.005]
            if at:
                dd = max(at)/2
            else:
                for k in range(1, int(t/2/0.01)+1):
                    q = Point(e[0]+dx*k*0.01, e[1]+dy*k*0.01)
                    hit2 = [tt for cl, tt in others if cl.distance(q) <= 0.006]
                    if hit2:
                        dd = k*0.01 + max(hit2)/2
                        break
            if end == 0:
                a = [e[0]+dx*dd, e[1]+dy*dd]
            else:
                b = [e[0]+dx*dd, e[1]+dy*dd]
            continue
        # march outward until outside the outline
        lo, hi = hit, hit+0.8
        for _ in range(40):
            mid = (lo+hi)/2
            if OUT_r.contains(Point(e[0]+dx*mid, e[1]+dy*mid)):
                lo = mid
            else:
                hi = mid
        d = max(lo-0.10, 0.0)
        if end == 0:
            a = [e[0]+dx*d, e[1]+dy*d]
        else:
            b = [e[0]+dx*d, e[1]+dy*d]
    ext_walls.append((tuple(a), tuple(b), t))
walls_r = ext_walls

# ---------------- emit ----------------
def r2(v):
    return round(v, 2)

def conv_pt(p):
    q = to_orig(Point(p))
    return [r2(q.x), r2(q.y)]

walls = []
for a, b, t in walls_r:
    pa, pb = to_orig(Point(a)), to_orig(Point(b))
    walls.append({'path': [[r2(pa.x), r2(pa.y)], [r2(pb.x), r2(pb.y)]], 'thickness': r2(t)})

labels = []
for key, unit, typ, p in spaces:
    lp = LABELS[key]
    lab = {'at': conv_pt(lp), 'type': typ}
    if unit is not None:
        lab['unit'] = unit
    labels.append(lab)

doors = [{'at': conv_pt(p), 'width': w, 'kind': k} for p, w, k in DOORS]

out = {'facade': FACADE, 'walls': walls, 'labels': labels, 'doors': doors}
json.dump(out, open('/home/agent/work/layout.json','w'))
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))
print('GAPS:', len(gaps))
for g in gaps[:40]:
    print('  ', g)
