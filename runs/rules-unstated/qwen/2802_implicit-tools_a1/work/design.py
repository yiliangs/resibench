import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, split

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
cores_raw = inp['cores']
cores = [Polygon(c['polygon']) for c in cores_raw]

th = math.atan2(2.14, 12.98)
C, S = math.cos(th), math.sin(th)
def to_l(p): return (p[0]*C - p[1]*S, p[0]*S + p[1]*C)
def to_g(p): return (p[0]*C + p[1]*S, -p[0]*S + p[1]*C)
ol = Polygon([to_l(p) for p in inp['outline']])

FAC = 0.3
s_w = to_l((0.94, 2.14))[0] + FAC          # west inner facade face
s_e = to_l((16.48, 15.48))[0] - FAC        # east inner facade face
t_s = to_l((0.94, 2.14))[1] + FAC          # south inner face
t_n = to_l((21.13, 43.58))[1] - FAC        # north inner face
W = s_e - s_w

st = {}
for c in cores_raw:
    b = Polygon([to_l(p) for p in c['polygon']]).bounds
    st.setdefault(c['type'], []).append(b)
stairs = sorted(st['staircase'], key=lambda b: b[1])   # (minx,miny,maxx,maxy) local
shafts = st['shaft']
s1, s2 = stairs
sh_by_t = sorted(shafts, key=lambda b: b[1])
shA, shB, shC1, shC2, shD, shE = sh_by_t

# ---- full-width walls ----
hd = 0.15   # half demising thickness (0.3 walls)
W0t = s1[1] - hd; W1t = s1[3] + hd
W2t = (shC1[3] + shC2[1]) / 2; W2th = shC2[1] - shC1[3]
W3t = s2[1] - hd; W4t = s2[3] + hd

walls_l = []   # (path_local, thickness)
labels_l = []  # (point_local, type, unit|None)
doors_l = []   # (point_local, width, kind, dir_local)  dir = wall direction unit vector

def clip_to_outline(p, d, shrink=0.02):
    # extend line p + t*d both ways, intersect with outline, return segment inside
    line = LineString([(p[0]-60*d[0], p[1]-60*d[1]), (p[0]+60*d[0], p[1]+60*d[1])])
    inter = line.intersection(ol)
    segs = []
    if inter.geom_type == 'LineString': segs = [inter]
    elif inter.geom_type == 'MultiLineString': segs = list(inter.geoms)
    # pick segment containing projection of p (or nearest)
    best = min(segs, key=lambda g: g.distance(Point(p)))
    c = list(best.coords)
    a, b = c[0], c[-1]
    L = best.length
    a = (a[0]+shrink*d[0], a[1]+shrink*d[1])
    b = (b[0]-shrink*d[0], b[1]-shrink*d[1])
    return [a, b]

def wall(path, t): walls_l.append((path, t))
def label(p, ty, u=None): labels_l.append((p, ty, u))
def door(p, w, k, d): doors_l.append((p, w, k, d))

# full width demising / landing walls
for t, tt in [(W0t,0.3),(W1t,0.3),(W2t,W2th),(W3t,0.3),(W4t,0.3)]:
    wall(clip_to_outline((0,t),(1,0)), tt)
# stair west walls
wall([(s1[0]-0.1, W0t),(s1[0]-0.1, W1t)], 0.2)
wall([(s2[0]-0.1, W3t),(s2[0]-0.1, W4t)], 0.2)
# shaft rings (0.1 wall, outer offset 0.05)
for b in shafts:
    x0,y0,x1,y1 = b[0]-0.05, b[1]-0.05, b[2]+0.05, b[3]+0.05
    wall([(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)], 0.1)

# stair doors (corridor -> staircase)
door((s1[0]-0.1, (W0t+W1t)/2), 1.0, 'room', (0,1))
door((s2[0]-0.1, (W3t+W4t)/2), 1.0, 'room', (0,1))
# public corridor labels
label((8.3, (s1[1]+shB[1])/2), 'corridor')
label((8.3, (s2[1]+shD[1])/2), 'corridor')

# ---- unit template ----
# tunables
P = dict(wbed=4.3, upas=5.6, umid=8.0, vbath=2.7, ubwc=6.8, vcross=3.9,
         vstore=5.5, vdusche=7.0, vbed1=3.6, vbed2=6.5, vkitch=2.6, ti=0.15)

units = [
    dict(i=0, t0=t_s,        t1=W0t-hd, ent='N'),
    dict(i=1, t0=W1t+hd,   t1=W2t-W2th/2, ent='S'),
    dict(i=2, t0=W2t+W2th/2, t1=W3t-hd, ent='N'),
    dict(i=3, t0=W4t+hd,   t1=t_n,      ent='S'),
]

def build_unit(u, P):
    i, t0, t1, ent = u['i'], u['t0'], u['t1'], u['ent']
    L = t1 - t0
    def gp(uu, vv):
        # unit-local (u from west inner face, v from far end toward entrance)
        s = s_w + uu
        t = t0 + vv if ent == 'N' else t1 - vv
        return (s, t)
    def gwalls(uu0, vv0, uu1, vv1, t, facade0=False, facade1=False):
        p0, p1 = gp(uu0,vv0), gp(uu1,vv1)
        d = (p1[0]-p0[0], p1[1]-p0[1]); n = math.hypot(*d); d = (d[0]/n, d[1]/n)
        if facade0 or facade1:
            seg = clip_to_outline(p0, d)
            a, b = seg
            if not facade0: a = p0
            if not facade1: b = p1
            # ensure ordering
            if (b[0]-a[0])*d[0]+(b[1]-a[1])*d[1] < 0: a,b = b,a
            wall([a,b], t)
        else:
            wall([p0,p1], t)
    ti = P['ti']
    wb, up, um = P['wbed'], P['upas'], P['umid']
    vb, uw, vc, vs, vd = P['vbath'], P['ubwc'], P['vcross'], P['vstore'], P['vdusche']
    v1, v2, vk = P['vbed1'], P['vbed2'], P['vkitch']
    far_facade = ent == 'N' and i in (0,) or ent == 'S' and i in (3,)
    vfar = -0.2 if far_facade else -(W2th/2)   # far end: plate facade or W2 centreline
    # A: bedrooms | middle  (far end -> entrance wall centreline)
    gwalls(wb, vfar, wb, L+hd, 0.25, facade0=far_facade)
    # B: passage | store/dusche (hall opens to passage)
    gwalls(up, vc, up, vd, ti)
    # C: middle | east rooms
    gwalls(um, vfar, um, L+hd, 0.25, facade0=far_facade)
    # D: bath/wc | cross passage
    gwalls(wb, vb, um, vb, ti)
    # E: bath | wc
    gwalls(uw, vfar, uw, vb, ti, facade0=far_facade)
    # F,G,H
    gwalls(up, vc, um, vc, ti)
    gwalls(up, vs, um, vs, ti)
    gwalls(up, vd, um, vd, ti)
    # I,J bedroom splits
    gwalls(-0.2, v1, wb, v1, ti, facade0=True)
    gwalls(-0.2, v2, wb, v2, ti, facade0=True)
    # K kitchen|living open
    gwalls(um, vk, W+0.2, vk, 0.0, facade1=True)
    # labels
    lab = [(2.15,1.8,'bedroom'),(2.15,(v1+v2)/2,'bedroom'),(2.15,(v2+L)/2,'bedroom'),
           (5.3,1.5,'bathroom'),(7.45,1.4,'bathroom'),
           ((up+um)/2,(vc+vs)/2,'storeroom'),((up+um)/2,(vs+vd)/2,'bathroom'),
           ((up+um)/2,(vd+L)/2,'corridor'),
           ((um+W)/2,(vk+L)/2,'living'),((um+W)/2,vk/2,'kitchen')]
    for uu,vv,ty in lab: label(gp(uu,vv), ty, i)
    # doors
    ent_u = 7.4
    door(gp(ent_u, L+hd), 1.0, 'entrance', (1,0))
    door(gp(um, (vd+L)/2 - 0.3), 0.9, 'room', (0,1))     # living from hall
    door(gp(wb, (vb+v1)/2), 0.7, 'room', (0,1))          # bed1
    door(gp(wb, (v1+v2)/2), 0.8, 'room', (0,1))          # bed2
    door(gp(wb, (v2+L)/2), 0.8, 'room', (0,1))           # bed3
    door(gp(5.0, vb), 0.8, 'room', (1,0))                # bath
    door(gp(7.45, vb), 0.7, 'room', (1,0))               # wc
    door(gp(up, (vc+vs)/2), 0.7, 'room', (0,1))          # store
    door(gp(up, (vs+vd)/2), 0.7, 'room', (0,1))          # dusche

for u in units: build_unit(u, P)

# ---- emit global, rounded ----
def r2(p): return [round(p[0],2), round(p[1],2)]
out = {'facade': FAC,
       'walls': [{'path':[r2(to_g(p)) for p in path], 'thickness': t} for path,t in walls_l],
       'labels': [{'at': r2(to_g(p)), 'type': ty, **({'unit':u} if u is not None else {})} for p,ty,u in labels_l],
       'doors': [{'at': r2(to_g(p)), 'width': w, 'kind': k} for p,w,k,d in doors_l]}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)

# ---- check in global coords with rounded data ----
fac = out['facade']
interior = outline.buffer(-fac, join_style=2)
wpos = [LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
        for w in out['walls'] if w['thickness'] > 0]
wzero = [LineString(w['path']).buffer(0.002, cap_style=2) for w in out['walls'] if w['thickness'] == 0]
wu = unary_union(wpos + wzero)
cu = unary_union(cores)
spaces = interior.difference(wu).difference(cu)
polys = list(spaces.geoms) if spaces.geom_type in ('MultiPolygon','GeometryCollection') else [spaces]
polys = [p for p in polys if p.geom_type=='Polygon' and p.area > 1e-6]

assigned = {}
unlab = []
report = []
for lb in out['labels']:
    pt = Point(lb['at'])
    hit = [k for k,p in enumerate(polys) if p.contains(pt)]
    if len(hit) != 1:
        report.append(('BAD LABEL', lb, len(hit))); continue
    k = hit[0]
    if k in assigned: report.append(('DOUBLE LABEL', lb, assigned[k]))
    assigned[k] = lb
net = {}
for k,p in enumerate(polys):
    if k in assigned:
        lb = assigned[k]
        if 'unit' in lb: net[lb['unit']] = net.get(lb['unit'],0)+p.area
        report.append(('room', lb['type'], lb.get('unit'), round(p.area,2)))
    else:
        unlab.append(p)
        report.append(('UNLABELED', round(p.area,3), list(p.centroid.coords)[0]))
covered = outline.area - unary_union(unlab).area if unlab else outline.area
print('coverage %.3f%%' % (100*covered/outline.area))
print('net areas:', {k: round(v,2) for k,v in sorted(net.items())}, 'target 113')
for r in report:
    if r[0] != 'room': print(r)
print('rooms:')
for r in sorted([r for r in report if r[0]=='room'], key=lambda r:(r[2] if r[2] is not None else -1, r[1])):
    print('  unit %s %-10s %6.2f' % (r[2], r[1], r[3]))

# door checks
wl = [(LineString(w['path']), w['thickness']) for w in out['walls']]
for dr in out['doors']:
    pt = Point(dr['at'])
    on = [(ln,t) for ln,t in wl if ln.distance(pt) < 0.012]
    if not on: print('DOOR NOT ON WALL', dr); continue
    ln, t = on[0]
    # direction along wall near point
    pr = ln.project(pt); pa = ln.interpolate(max(0,pr-0.05)); pb = ln.interpolate(min(ln.length,pr+0.05))
    d = (pb.x-pa.x, pb.y-pa.y); n = math.hypot(*d); d=(d[0]/n,d[1]/n)
    a = (pt.x-d[0]*dr['width']/2, pt.y-d[1]*dr['width']/2)
    b = (pt.x+d[0]*dr['width']/2, pt.y+d[1]*dr['width']/2)
    if ln.distance(Point(a))>0.02 or ln.distance(Point(b))>0.02:
        print('DOOR OVERFLOWS WALL', dr)
    nrm = (-d[1], d[0]); off = t/2 + 0.06
    s1p = Point(pt.x+nrm[0]*off, pt.y+nrm[1]*off); s2p = Point(pt.x-nrm[0]*off, pt.y-nrm[1]*off)
    def space_of(q):
        for k,p in enumerate(polys):
            if p.contains(q): return assigned.get(k, ('unlabeled',))
        if cu.contains(q): return ('core',)
        return None
    A, B = space_of(s1p), space_of(s2p)
    if A is None or B is None or A == B:
        print('DOOR CONNECTS?', dr, A, B)
print('doors:', len(out['doors']), 'walls:', len(out['walls']), 'labels:', len(out['labels']))
