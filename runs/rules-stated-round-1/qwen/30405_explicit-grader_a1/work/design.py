import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split, polygonize
from shapely.affinity import rotate
import numpy as np

TH = 37.3
A = math.radians(TH)
C, S = math.cos(A), math.sin(A)

def to_global(pts):
    return [[round(x*C - y*S, 2), round(x*S + y*C, 2)] for x, y in pts]

data = json.load(open('input.json'))
OUT = rotate(Polygon(data['outline']), -TH, origin=(0,0))
CORES = [rotate(Polygon(c['polygon']), -TH, origin=(0,0)) for c in data['cores']]
FAC = 0.35

# room rects in local frame: (unit, type, x0, y0, x1, y1)
R = []
def room(u, t, x0, y0, x1, y1, rid=None):
    R.append((u, t, box(x0, y0, x1, y1), rid if rid else f'{u}:{t}:{len(R)}'))

# ---- unit 0 (4.5, 86) left end + below stair1
room(0,'living',   5.25, 2.9,  9.6, 6.83, 'u0living')
room(0,'living',   9.6, 2.9,  9.9, 3.6, 'u0living')
room(0,'bedroom',  9.6, 3.6, 13.75, 6.83)   # B1
room(0,'kitchen',  9.9, 1.56, 13.75, 3.6)
room(0,'corridor', 9.9, 0.0, 15.6, 1.56, 'u0hall')    # hall main
room(0,'corridor', 7.0, 0.9,  9.9, 2.9, 'u0hall')     # hall2
room(0,'corridor', 9.3,-0.6, 12.0, 0.9, 'u0hall')     # hall4
room(0,'corridor',12.0,-0.6, 15.6, 0.0, 'u0hall')     # hall3
room(0,'bedroom',  4.2,-4.0, 9.3, 0.9)     # B2
room(0,'bathroom', 4.2, 1.9, 7.0, 2.9)     # bath2
room(0,'storeroom',4.2, 0.9, 7.0, 1.9)
room(0,'bathroom', 9.3,-5.62,11.3,-0.6)      # bath1
room(0,'storeroom',11.3,-5.62,12.2,-0.6)     # store2
room(0,'bedroom', 12.2,-5.62,15.6,-0.6)     # B3

# ---- unit 1 (3.5, 74) middle-left
room(1,'living',  16.14, 2.75, 20.6, 6.83)
room(1,'bedroom', 20.6, 2.75, 23.7, 6.83)    # B1
room(1,'kitchen', 19.6, 0.4, 23.7, 2.75)
room(1,'corridor',15.6, 0.4, 19.6, 2.75, 'u1hall')     # hall
room(1,'corridor',15.6,-1.6, 19.5, 0.4, 'u1hall')     # hall2
room(1,'bedroom', 19.5,-5.62, 23.7, 0.4)     # B2
room(1,'bathroom',15.6,-5.62,18.2,-1.6)
room(1,'storeroom',18.2,-5.62,19.5,-1.6)

# ---- unit 2 (4.5, 87) middle-right + below stair2
room(2,'living',  23.7, 1.6, 23.91, 6.83, 'u2living')
room(2,'living',  23.91,1.6, 27.8, 5.25, 'u2living')
room(2,'bedroom', 27.8, 1.6, 31.28, 5.25)   # B1
room(2,'kitchen', 23.7,-1.5, 26.4, 1.6)
room(2,'corridor',26.4, 0.03,31.28,1.6, 'u2hall')     # hallA
room(2,'corridor',26.4,-1.5, 34.5, 0.03, 'u2hall')    # hallB
room(2,'bedroom', 23.7,-5.61,27.6,-1.5)     # B2
room(2,'bathroom',27.6,-7.2, 29.2,-1.5)     # bath1
room(2,'storeroom',29.2,-4.4,31.4,-1.5)
room(2,'bathroom',29.2,-7.2, 31.4,-4.4)     # bath2 (ensuite B3)
room(2,'bedroom', 31.4,-7.2, 34.5,-1.5)     # B3

# ---- unit 3 (3.5, 73) right end
room(3,'living',  33.72,1.6, 38.6, 5.25)
room(3,'bedroom', 38.6, 0.03,43.3, 5.25)    # B1
room(3,'corridor',33.72,0.03,38.6,1.6, 'u3hall')      # hall band
room(3,'corridor',37.0,-3.2, 38.6, 0.03, 'u3hall')    # conn
room(3,'corridor',34.5,-4.8, 36.2,-1.8, 'u3hall')     # arm
room(3,'corridor',36.2,-3.2, 37.0,-1.8, 'u3hall')     # link
room(3,'kitchen', 34.5,-1.8, 37.0, 0.03)
room(3,'bedroom', 38.6,-5.6, 43.3, 0.03)    # B2
room(3,'bathroom',36.2,-7.2, 38.6,-3.2)
room(3,'storeroom',34.5,-7.2,36.2,-4.8)

# ---------- wall generation ----------
segs = []  # (p1, p2, thickness)
def add_seg(p1, p2, t):
    if math.dist(p1, p2) > 0.02:
        segs.append((p1, p2, t))

def edge_mid_out(p1, p2, rect):
    mx, my = (p1[0]+p2[0])/2, (p1[1]+p2[1])/2
    cx, cy = rect.centroid.x, rect.centroid.y
    dx, dy = mx-cx, my-cy
    n = math.hypot(dx, dy)
    return (mx + 0.03*dx/n, my + 0.03*dy/n)

def lines_of(g):
    if g.is_empty: return []
    gs = g.geoms if hasattr(g,'geoms') else [g]
    return [x for x in gs if x.geom_type=='LineString' and x.length>0.02]

# pairwise shared edges
for i in range(len(R)):
    u,t,r,rid = R[i]
    for j in range(i+1,len(R)):
        u2,t2,r2,rid2 = R[j]
        if rid==rid2: continue
        inter = r.boundary.intersection(r2.boundary)
        th = 0.25 if u!=u2 else 0.15
        for g in lines_of(inter):
            add_seg(tuple(g.coords[0]), tuple(g.coords[-1]), th)

# boundary edges: gap walls (core walls handled from core faces below)
allrects = unary_union([r for _,_,r,_ in R])
INNER = OUT.buffer(-FAC)
for i,(u,t,r,rid) in enumerate(R):
    others = unary_union([r2 for k,(_,_,r2,rid2) in enumerate(R) if k!=i])
    x0,y0,x1,y1 = r.bounds
    edges = [((x0,y0),(x1,y0)), ((x1,y0),(x1,y1)), ((x1,y1),(x0,y1)), ((x0,y1),(x0,y0))]
    for p1,p2 in edges:
        ln = LineString([p1,p2])
        rem = ln.difference(others.buffer(1e-9))
        ex,ey = p2[0]-p1[0], p2[1]-p1[1]
        el = math.hypot(ex,ey)
        nx,ny = ey/el, -ex/el   # outward normal (CCW rects)
        for g in lines_of(rem):
            q1,q2 = g.coords[0], g.coords[-1]
            mx,my = (q1[0]+q2[0])/2,(q1[1]+q2[1])/2
            pm = Point(mx+0.03*nx, my+0.03*ny)
            if any(c.covers(pm) for c in CORES):
                continue
            if INNER.covers(pm):
                add_seg((q1[0],q1[1]),(q2[0],q2[1]),0.15)

# core walls: offset 0.1 outward from actual core faces, thickness 0.2
core_wall_segs = []
for c in CORES:
    cs = list(c.exterior.coords)
    if c.exterior.is_ccw:
        sgn = 1
    else:
        sgn = -1
    for k in range(len(cs)-1):
        p1,p2 = cs[k],cs[k+1]
        ex,ey = p2[0]-p1[0], p2[1]-p1[1]
        el = math.hypot(ex,ey)
        if el<0.05: continue
        nx,ny = sgn*ey/el, -sgn*ex/el
        mx,my = (p1[0]+p2[0])/2,(p1[1]+p2[1])/2
        pm = Point(mx+0.05*nx, my+0.05*ny)
        if any(r.covers(pm) for _,_,r,_ in R):
            ux,uy = ex/el, ey/el
            q1 = (p1[0]+0.1*nx-0.12*ux, p1[1]+0.1*ny-0.12*uy)
            q2 = (p2[0]+0.1*nx+0.12*ux, p2[1]+0.1*ny+0.12*uy)
            add_seg(q1,q2,0.2)
            core_wall_segs.append((q1,q2,nx,ny))

def entrance_on(core_idx, edge_pt, frac):
    # find core wall seg whose midpoint is nearest to target face point
    best=None; bd=1e9
    for q1,q2,nx,ny in core_wall_segs:
        mx,my=(q1[0]+q2[0])/2,(q1[1]+q2[1])/2
        d=math.hypot(mx-edge_pt[0],my-edge_pt[1])
        if d<bd: bd=d; best=(q1,q2)
    q1,q2=best
    return (q1[0]+frac*(q2[0]-q1[0]), q1[1]+frac*(q2[1]-q1[1]))

# walls through facade bumps
add_seg((4.2,0.9),(5.25,0.9),0.15)
add_seg((4.2,1.9),(5.25,1.9),0.15)
add_seg((42.2,0.03),(43.3,0.03),0.15)

# clip segs to outline, merge collinear
from shapely.ops import linemerge
clipped = []
for p1,p2,t in segs:
    ln = LineString([p1,p2]).intersection(OUT.buffer(0.001))
    if ln.is_empty: continue
    geoms = ln.geoms if hasattr(ln,'geoms') else [ln]
    for g in geoms:
        if g.geom_type=='LineString' and g.length>0.02:
            clipped.append((tuple(g.coords[0]),tuple(g.coords[-1]),t))

# merge collinear touching segments of same thickness
def key_dir(p1,p2):
    dx,dy = p2[0]-p1[0], p2[1]-p1[1]
    if abs(dx)<1e-9: return ('v', round(p1[0],6))
    if abs(dy)<1e-9: return ('h', round(p1[1],6))
    return ('o', round(math.atan2(dy,dx),4))
groups = {}
for p1,p2,t in clipped:
    k = key_dir(p1,p2)+(t,)
    groups.setdefault(k,[]).append((p1,p2))
merged = []
for k,ss in groups.items():
    if k[0]=='o':
        merged += [(p1,p2,k[-1]) for p1,p2 in ss]; continue
    ax = 0 if k[0]=='h' else 1
    ivs = sorted((min(p1[ax],p2[ax]),max(p1[ax],p2[ax])) for p1,p2 in ss)
    cur = list(ivs[0])
    out = []
    for a,b in ivs[1:]:
        if a <= cur[1]+1e-6: cur[1]=max(cur[1],b)
        else: out.append(cur); cur=[a,b]
    out.append(cur)
    for a,b in out:
        if k[0]=='h': merged.append(((a,k[1]),(b,k[1]),k[-1]))
        else: merged.append(((k[1],a),(k[1],b),k[-1]))

walls = [{"path": to_global([p1,p2]), "thickness": t} for p1,p2,t in merged]

# ---------- labels (local -> global) ----------
label_pts = {
 (0,'living'):(7.5,4.8), (0,'bedroom'):(11.8,5.2), (0,'kitchen'):(11.8,2.6),
 (0,'corridor'):(13.0,0.8), (0,'bathroom'):(6.1,2.8), (0,'storeroom'):(6.1,1.4),
}
# need distinct labels per space; pick points manually per space
labels_local = [
 (0,'living',(7.5,4.8)),
 (0,'bedroom',(11.8,5.2)),
 (0,'bedroom',(7.0,-1.5)),
 (0,'bedroom',(13.8,-3.0)),
 (0,'kitchen',(11.8,2.6)),
 (0,'corridor',(13.0,0.8)),
 (0,'bathroom',(6.1,2.4)),
 (0,'bathroom',(10.3,-2.3)),
 (0,'storeroom',(6.1,1.4)),
 (0,'storeroom',(11.75,-3.0)),
 (1,'living',(18.3,4.8)),
 (1,'bedroom',(22.1,4.8)),
 (1,'bedroom',(21.3,-1.8)),
 (1,'kitchen',(22.1,1.5)),
 (1,'corridor',(18.0,1.5)),
 (1,'bathroom',(16.9,-4.3)),
 (1,'storeroom',(18.6,-4.3)),
 (2,'living',(25.7,3.4)),
 (2,'bedroom',(29.5,3.4)),
 (2,'bedroom',(25.3,-3.5)),
 (2,'bedroom',(32.9,-4.3)),
 (2,'kitchen',(25.0,0.0)),
 (2,'corridor',(29.0,0.8)),
 (2,'bathroom',(28.4,-3.5)),
 (2,'bathroom',(30.3,-5.8)),
 (2,'storeroom',(30.3,-3.0)),
 (3,'living',(36.1,3.4)),
 (3,'bedroom',(40.4,2.6)),
 (3,'bedroom',(40.4,-2.8)),
 (3,'kitchen',(35.7,-0.9)),
 (3,'corridor',(36.0,0.8)),
 (3,'bathroom',(37.4,-4.4)),
 (3,'storeroom',(35.3,-6.0)),
]
labels = [{"at": to_global([p])[0], "type": t, "unit": u} for u,t,p in labels_local]

# ---------- doors ----------
doors_local = [
 # entrances (on core walls, offset lines)
 (entrance_on(0,(14.7,1.564),(14.7-16.14)/(13.75-16.14)),1.0,'entrance'),
 (entrance_on(1,(16.13,4.5),(4.5-6.53)/(1.57-6.53)),1.0,'entrance'),
 (entrance_on(2,(32.5,0.035),(32.5-33.71)/(31.28-33.71)),1.0,'entrance'),
 (entrance_on(3,(33.715,3.0),(3.0-4.94)/(0.04-4.94)),1.0,'entrance'),
 # unit 0
 ((9.6,5.0),0.9,'room'),    # B1 from living
 ((8.5,2.9),0.9,'room'),    # living from hall2
 ((12.0,1.56),0.9,'room'),  # kitchen from hall
 ((8.0,0.9),0.9,'room'),    # B2 from hall2
 ((7.0,2.4),0.8,'room'),    # bath2 from hall2
 ((7.0,1.4),0.8,'room'),    # storage from hall2
 ((10.3,-0.6),0.9,'room'),  # bath1 from hall4
 ((11.75,-0.6),0.7,'room'), # store2 from hall4
 ((13.8,-0.6),0.9,'room'),  # B3 from hall3
 # unit 1
 ((18.0,2.75),0.9,'room'),   # living from hall
 ((20.6,4.5),0.9,'room'),   # B1 from living
 ((19.6,1.5),0.9,'room'),   # kitchen from hall
 ((19.5,-1.0),0.9,'room'),   # B2 from hall2
 ((17.0,-1.6),0.9,'room'),  # bath from hall2
 ((18.85,-1.6),0.9,'room'),  # storage from hall2
 # unit 2
 ((27.1,1.6),0.9,'room'),   # living from hallA
 ((29.5,1.6),0.9,'room'),   # B1 from hallA
 ((26.4,0.6),0.9,'room'),   # kitchen from hall
 ((27.0,-1.5),0.9,'room'),  # B2 from hallB
 ((28.4,-1.5),0.9,'room'),  # bath1 from hallB
 ((30.3,-1.5),0.9,'room'),  # storage from hallB
 ((32.5,-1.5),0.9,'room'),  # B3 from hallB
 ((31.4,-5.8),0.9,'room'),  # bath2 from B3
 # unit 3
 ((36.0,1.6),0.9,'room'),   # living from band
 ((38.6,0.8),0.9,'room'),   # B1 from band
 ((35.7,0.03),0.9,'room'),  # kitchen from band
 ((38.6,-1.5),0.9,'room'),  # B2 from conn
 ((37.5,-3.2),0.9,'room'),  # bath from conn
 ((36.2,-4.0),0.9,'room'),  # bath from arm
 ((35.3,-4.8),0.9,'room'),  # storage from arm
]
doors = [{"at": to_global([p])[0], "width": w, "kind": k} for p,w,k in doors_local]

out = {"facade": FAC, "walls": walls, "labels": labels, "doors": doors}
json.dump(out, open('layout.json','w'))
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))

# ---------- local check: build rooms ----------
facband = OUT.difference(OUT.buffer(-FAC))
wallu = unary_union([LineString([p1,p2]).buffer(t/2, cap_style=3) for p1,p2,t in merged]) if merged else Polygon()
coreu = unary_union(CORES)
free = OUT.difference(facband).difference(wallu).difference(coreu)
rooms = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
print('n spaces', len(rooms))
units_area = {}
unlabeled = []
for g in rooms:
    lab = None
    for u,t,p in labels_local:
        if g.covers(Point(p)):
            lab = (u,t); break
    if lab is None:
        unlabeled.append((round(g.area,2), [round(v,2) for v in g.bounds]))
        continue
    u,t = lab
    if t!='balcony':
        units_area[u] = units_area.get(u,0)+g.area
    print(f'u{u} {t:10s} {g.area:6.2f}')
print('unit totals', {k:round(v,1) for k,v in sorted(units_area.items())})
print('targets', {0:86,1:74,2:87,3:73})
print('unlabeled', unlabeled)
covered = unary_union([g for g in rooms]).area + coreu.area + facband.area + wallu.area
print('coverage approx', round(100*(unary_union([facband,wallu,coreu,unary_union(rooms)]).area)/OUT.area,2))
