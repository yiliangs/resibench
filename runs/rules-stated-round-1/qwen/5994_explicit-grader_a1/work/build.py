import json, math
from shapely.geometry import Polygon, box, LineString, Point, MultiLineString, MultiPolygon
from shapely.ops import unary_union, substring
from shapely.validation import make_valid

data = json.load(open('/home/agent/work/input.json'))
TH = 26.44
c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
def R(p): return (p[0]*c + p[1]*s, -p[0]*s + p[1]*c)
def Ri(p):
    cc, ss = math.cos(math.radians(-TH)), math.sin(math.radians(-TH))
    return (round(p[0]*cc + p[1]*ss, 2), round(-p[0]*ss + p[1]*cc, 2))

outline = Polygon([R(p) for p in data['outline']])
cores = []
for core in data['cores']:
    p = core['polygon']
    if isinstance(p, dict):
        cores.append(Polygon([R(q) for q in p['exterior']], [[R(q) for q in h] for h in p.get('holes', [])]))
    else:
        cores.append(Polygon([R(q) for q in p]))
coreU = unary_union(cores)
free = outline.difference(coreU)

FAC = 0.15
TW = 0.10
TD = 0.15

# ---- corridor ----
spine = box(24.0, 1.7, 25.4, 23.4)
band  = box(25.4, 1.7, 39.6, 3.22)
pockB = box(25.4, 22.0, 29.5, 23.4)
corridor = unary_union([spine, band, pockB]).intersection(free)

# ---- loggias ----
log1 = box(32.5, -4.86, 39.6, 1.7).intersection(outline)
log3 = box(15.8, 11.5, 17.8, 22.5).intersection(outline)
log5 = box(33.8, 7.0, 36.6, 17.0).intersection(outline)
loggias = {1:log1, 3:log3, 5:log5}

# ---- unit gross regions ----
U1 = free.intersection(box(10, -10, 45, 1.7)).difference(log1)
U2 = free.intersection(box(10, 1.7, 24.0, 11.3))
U3 = free.intersection(box(10, 11.3, 24.0, 23.4)).difference(log3)
U5 = free.intersection(unary_union([box(25.4, 3.22, 45, 18.38), box(25.4, 18.38, 29.18, 22.0)])).difference(pockB).difference(log5)
U0 = free.intersection(box(10, 23.4, 26.5, 40))
U4 = free.intersection(unary_union([box(26.5, 23.4, 45, 40), box(29.18, 21.2, 45, 23.4)])).difference(pockB)
regions = {0:U0, 1:U1, 2:U2, 3:U3, 4:U4, 5:U5}

# ---- rooms: (unit, name, type, rect) ----
rooms = []
def rm(u, name, typ, x0,y0,x1,y1): rooms.append((u,name,typ,(x0,y0,x1,y1)))
# U0 north-west 3.5
rm(0,'hall','corridor', 21.0,23.4,26.5,26.0)
rm(0,'hall','corridor', 24.0,26.0,26.5,30.0)
rm(0,'kitchen','kitchen', 21.0,26.0,24.0,28.0)
rm(0,'bath','bathroom', 21.0,28.0,24.0,30.0)
rm(0,'living','living', 15.8,23.4,21.0,30.0)
rm(0,'bed1','bedroom', 15.8,30.0,21.0,34.0)
rm(0,'bed2','bedroom', 21.0,30.0,26.5,34.0)
# U4 north-east 3.5
rm(4,'hall','corridor', 26.5,23.4,29.0,29.0)
rm(4,'bath','bathroom', 26.5,29.0,29.0,34.0)
rm(4,'living','living', 29.0,21.0,36.6,26.0)
rm(4,'living','living', 32.0,26.0,36.6,28.0)
rm(4,'kitchen','kitchen', 29.0,26.0,32.0,28.0)
rm(4,'bed1','bedroom', 29.0,28.0,33.0,34.0)
rm(4,'bed2','bedroom', 33.0,28.0,36.6,34.0)
# U1 south 5.5
rm(1,'hall','corridor', 23.0,-0.5,28.0,1.7)
rm(1,'hall','corridor', 23.0,-3.5,24.0,-0.5)
rm(1,'bath1','bathroom', 24.0,-2.0,26.0,-0.5)
rm(1,'bath2','bathroom', 26.0,-2.0,28.0,-0.5)
rm(1,'hall','corridor', 15.8,-3.5,23.0,-2.0)
rm(1,'bed1','bedroom', 15.8,-7.9,23.0,-3.5)
rm(1,'bed2','bedroom', 15.8,-2.0,23.0,1.7)
rm(1,'bed3','bedroom', 23.0,-7.9,28.0,-3.5)
rm(1,'bed3','bedroom', 24.0,-3.5,28.0,-2.0)
rm(1,'bed4','bedroom', 30.5,-6.95,34.0,-2.0)
rm(1,'living','living', 28.0,-2.0,34.0,1.7)
rm(1,'kitchen','kitchen', 28.0,-6.95,30.5,-2.0)
# U2 west-south 2.5
rm(2,'hall','corridor', 22.0,4.0,24.0,9.0)
rm(2,'kitchen','kitchen', 22.0,1.7,24.0,4.0)
rm(2,'bath','bathroom', 22.0,9.0,24.0,11.3)
rm(2,'living','living', 15.8,1.7,22.0,6.5)
rm(2,'bed','bedroom', 15.8,6.5,22.0,11.3)
# U3 west-north 2.5
rm(3,'hall','corridor', 22.5,14.0,24.0,21.0)
rm(3,'kitchen','kitchen', 22.5,11.3,24.0,14.0)
rm(3,'bath','bathroom', 22.5,21.0,24.0,23.4)
rm(3,'living','living', 15.8,11.3,22.5,17.0)
rm(3,'bed','bedroom', 15.8,17.0,22.5,23.4)
# U5 east-mid 4.5
rm(5,'kitchen','kitchen', 25.4,3.22,30.14,6.09)
rm(5,'hall','corridor', 27.5,6.09,29.5,18.38)
rm(5,'hall','corridor', 25.4,14.0,27.5,18.38)
rm(5,'bath1','bathroom', 25.4,6.09,27.5,9.0)
rm(5,'bath2','bathroom', 25.4,9.0,27.5,12.0)
rm(5,'store','storeroom', 25.4,12.0,27.5,14.0)
rm(5,'store2','storeroom', 25.4,18.38,28.0,22.0)
rm(5,'hall','corridor', 28.0,18.38,29.18,22.0)
rm(5,'living','living', 29.5,6.09,36.6,9.2)
rm(5,'bed1','bedroom', 29.5,9.2,36.6,12.3)
rm(5,'bed2','bedroom', 29.5,12.3,36.6,15.4)
rm(5,'bed3','bedroom', 29.5,15.4,36.6,18.38)

# build clipped room polys (union rects sharing same unit+name)
from collections import OrderedDict
grouped = OrderedDict()
for u,name,typ,rect in rooms:
    p = box(*rect).intersection(regions[u])
    key = (u,name)
    if key not in grouped: grouped[key] = [typ, []]
    if p.area > 0.05: grouped[key][1].append(p)
spaces = []
for (u,name),(typ,parts) in grouped.items():
    if not parts: continue
    poly = unary_union(parts)
    if poly.area > 0.3:
        spaces.append((u,name,typ,poly))
for u,l in [(1,log1),(3,log3),(5,log5)]:
    spaces.append((('log',u),'loggia','balcony',l))
# corridor: label each connected component
corr_parts = list(corridor.geoms) if isinstance(corridor, MultiPolygon) else [corridor]
for k,cp in enumerate(corr_parts):
    if cp.area > 0.3:
        spaces.append(('corr','corridor%d'%k,'corridor',cp))

# open-plan pairs (same unit, thickness 0): (unit,nameA,nameB)
OPEN = {(1,'living','kitchen'),(4,'living','kitchen')}

def owner_of(sp):
    o = sp[0]
    if o == 'corr': return 'corr'
    if isinstance(o, tuple): return ('log', o[1])
    return o

# ---- generate walls as room boundary rings ----
walls = []  # (path_rot, thickness)
def add_wall(line, t):
    if line is None or line.is_empty: return
    if hasattr(line, 'geoms'):
        for g in line.geoms: add_wall(g, t)
        return
    if not isinstance(line, LineString): return
    if line.length < 0.05: return
    walls.append((list(line.coords), t))

def norm_poly(g):
    if g is None or g.is_empty: return None
    if isinstance(g, Polygon): return g
    if isinstance(g, MultiPolygon): return g
    if hasattr(g, 'geoms'):
        ps = [x for x in g.geoms if isinstance(x, Polygon) and not x.is_empty]
        if not ps: return None
        return unary_union(ps)
    return None
spaces = [(o,nm,t,norm_poly(p)) for (o,nm,t,p) in spaces]
spaces = [sp for sp in spaces if sp[3] is not None]

def is_open(a, b):
    oa, ob = owner_of(a), owner_of(b)
    if oa != ob or isinstance(oa, tuple): return False
    return (oa, a[1], b[1]) in OPEN or (oa, b[1], a[1]) in OPEN

outline_b = outline.boundary
for i, a in enumerate(spaces):
    b = a[3].boundary
    # remove facade edges (lying on outline)
    fac = b.intersection(outline_b)
    if fac is not None and not fac.is_empty:
        b = b.difference(fac)
    if owner_of(a) == 'corr':
        ce = b.intersection(coreU.boundary)
        if ce is not None and not ce.is_empty:
            b = b.difference(ce)
    # remove open-plan shared edges from physical ring; add 0-thickness separator
    for j, other in enumerate(spaces):
        if i == j: continue
        if is_open(a, other):
            sh = a[3].boundary.intersection(other[3].boundary)
            if sh is not None and not sh.is_empty:
                b = b.difference(sh)
                if j > i:
                    add_wall(sh, 0.0)
    add_wall(b, TW)

# ---- doors (rotated coords): (point, width, kind) ----
doors = [
    ((24.7,23.4),1.0,'entrance'),   # U0
    ((27.5,23.4),1.0,'entrance'),   # U4
    ((26.5,1.7),1.0,'entrance'),    # U1
    ((24.0,6.0),1.0,'entrance'),    # U2
    ((24.0,17.0),1.0,'entrance'),   # U3
    ((25.4,16.0),1.0,'entrance'),   # U5
    # U0
    ((21.0,24.5),0.85,'room'),  # living-hall
    ((22.5,26.0),0.85,'room'),  # kitchen-hall
    ((24.0,29.0),0.85,'room'),  # bath-hall
    ((18.0,30.0),0.85,'room'),  # bed1-living
    ((25.0,30.0),0.85,'room'),  # bed2-hall
    # U4
    ((29.0,24.5),0.85,'room'),  # living-hall
    ((27.5,29.0),0.85,'room'),  # bath-hall
    ((32.5,28.0),0.85,'room'),  # bed1-living
    ((34.5,28.0),0.85,'room'),  # bed2-living
    # U1
    ((28.0,0.5),0.85,'room'),   # living-hall
    ((23.0,0.5),0.85,'room'),   # bed2-hallA
    ((20.0,-2.0),0.85,'room'),  # bed2-passage
    ((20.0,-3.5),0.85,'room'),  # bed1-passage
    ((24.0,-2.7),0.85,'room'),  # bed3b-hallB
    ((25.0,-0.5),0.85,'room'),  # bath1-hallA
    ((27.0,-0.5),0.85,'room'),  # bath2-hallA
    ((32.5,-2.0),0.85,'room'),  # bed4-living
    ((32.5,0.0),0.9,'room'),    # living-log1
    # U2
    ((22.0,4.5),0.85,'room'),   # living-hall
    ((22.0,8.0),0.85,'room'),   # bed-hall
    ((23.0,4.0),0.85,'room'),   # kitchen-hall
    ((23.0,9.0),0.85,'room'),   # bath-hall
    # U3
    ((22.5,14.5),0.85,'room'),  # living-hall
    ((22.5,20.0),0.85,'room'),  # bed-hall
    ((23.2,14.0),0.85,'room'),  # kitchen-hall
    ((23.2,21.0),0.85,'room'),  # bath-hall
    ((17.8,14.0),0.9,'room'),   # living-log3
    # U5
    ((29.5,7.5),0.85,'room'),   # living-hallA
    ((29.5,10.7),0.85,'room'),  # bed1-hallA
    ((29.5,13.8),0.85,'room'),  # bed2-hallA
    ((29.5,16.8),0.85,'room'),  # bed3-hallA
    ((27.5,7.5),0.85,'room'),   # bath1-hallA
    ((27.5,10.5),0.85,'room'),  # bath2-hallA
    ((27.5,13.0),0.85,'room'),  # store-hallA
    ((28.5,6.09),0.85,'room'),  # kitchen-hallA
    ((26.5,18.38),0.85,'room'), # store2-hallB
    ((33.8,8.0),0.9,'room'),    # living-log5
]

# ---- labels ----
labels = []
for sp in spaces:
    o,name,typ,poly = sp
    pt = poly.representative_point()
    if o == 'corr':
        labels.append((pt, 'corridor', None))
    elif isinstance(o, tuple):
        labels.append((pt, 'balcony', o[1]))
    else:
        labels.append((pt, typ, o))

# ================= local converter =================
def wall_band(coords, t):
    if t <= 0: return None
    ls = LineString(coords)
    return ls.buffer(t/2.0, cap_style=1, join_style=1)

def convert():
    inner = outline.buffer(-FAC)
    bands = [wall_band(w[0], w[1]) for w in walls if w[1] > 0]
    solid = unary_union([coreU] + [b for b in bands if b])
    avail = inner.difference(solid)
    # split cells by 0-thickness (open plan) separators
    from shapely.ops import split as shsplit
    zero_lines = [LineString(w[0]) for w in walls if w[1] == 0]
    if zero_lines:
        ml = unary_union(zero_lines)
        try:
            avail = shsplit(avail, ml)
        except Exception:
            pass
    # door openings reconnect
    door_polys = []
    for (pt, w, k) in doors:
        # find wall containing pt, get direction
        best = None
        for coords, t in walls:
            if t <= 0: continue
            ls = LineString(coords)
            if ls.distance(Point(pt)) < t/2 + 0.02:
                # direction along wall near pt
                d = ls.project(Point(pt))
                p1 = ls.interpolate(max(0, d-0.5)); p2 = ls.interpolate(min(ls.length, d+0.5))
                ang = math.atan2(p2.y-p1.y, p2.x-p1.x)
                best = (ang, t); break
        if best is None:
            ang, t = 0, TD
        else:
            ang, t = best
        dx, dy = math.cos(ang), math.sin(ang)
        seg = LineString([(pt[0]-dx*w/2, pt[1]-dy*w/2), (pt[0]+dx*w/2, pt[1]+dy*w/2)])
        door_polys.append(seg.buffer(t/2+0.03, cap_style=2))
    polys = list(avail.geoms) if isinstance(avail, MultiPolygon) else [avail]
    polys = [p for p in polys if p.area > 0.05]
    # match labels to wall-enclosed cells (doors do not merge areas)
    result = []
    for pt, typ, u in labels:
        found = None
        for poly in polys:
            if poly.contains(Point(pt)):
                found = poly; break
        result.append((pt, typ, u, found.area if found else 0.0, found))
    return result, polys

if __name__ == '__main__':
    # coverage check per unit
    for u, reg in regions.items():
        parts = [sp[3] for sp in spaces if sp[0]==u]
        if u in loggias: parts.append(loggias[u])
        cov = unary_union(parts)
        miss = reg.difference(cov).area
        over = cov.difference(reg).area
        print('U%d coverage missing %.2f over %.2f' % (u, miss, over))
    res, polys = convert()
    print('num spaces', len(polys), 'labels', len(labels))
    unit_net = {}
    seen = {}
    for pt, typ, u, area, poly in res:
        tag = 'corr' if u is None else ('log%d'%u if typ=='balcony' else 'U%d'%u)
        print('%-6s %-10s area %6.2f  at (%.2f,%.2f)' % (tag, typ, area, pt.x, pt.y))
        if u is not None and typ != 'balcony' and poly is not None:
            key = (u, id(poly))
            if key not in seen:
                seen[key] = True
                unit_net[u] = unit_net.get(u,0)+area
    print('--- unit net ---')
    targets = {0:98,1:134,2:71,3:72,4:96,5:126}
    for u in sorted(unit_net):
        t = targets[u]; a = unit_net[u]
        ok = abs(a-t)/t <= 0.10
        print('U%d net %.1f target %d dev %+.1f%% %s' % (u,a,t,(a-t)/t*100, 'OK' if ok else 'FAIL'))
    print('corridor share', corridor.area/850.44)
    # unmatched labels
    for pt,typ,u,area,poly in res:
        if poly is None: print('UNMATCHED LABEL', typ, u, pt)
    # ---- emit layout.json ----
    seen_w = set()
    out_walls = []
    for coords, t in walls:
        rc = [Ri(p) for p in coords]
        # drop consecutive duplicates
        clean = []
        for p in rc:
            if not clean or clean[-1] != p:
                clean.append(p)
        for a, b in zip(clean[:-1], clean[1:]):
            if a == b: continue
            key = (frozenset([a,b]), round(t,3))
            if key in seen_w: continue
            seen_w.add(key)
            out_walls.append({"path": [list(a), list(b)], "thickness": round(t,3)})
    out_labels = []
    for pt, typ, u in labels:
        d = {"at": Ri((pt.x, pt.y)), "type": typ}
        if u is not None: d["unit"] = u
        out_labels.append(d)
    out_doors = [{"at": Ri(pt), "width": w, "kind": k} for (pt,w,k) in doors]
    out = {"facade": FAC, "walls": out_walls, "labels": out_labels, "doors": out_doors}
    json.dump(out, open('/home/agent/work/layout.json','w'))
    print('WROTE layout.json: %d walls %d labels %d doors' % (len(out_walls), len(out_labels), len(out_doors)))
