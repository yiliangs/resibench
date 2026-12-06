import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString, GeometryCollection
from shapely.ops import unary_union, shared_paths
from render import render

data = json.load(open('input.json'))
ANG = math.radians(-16.22)
a=(math.cos(ANG),math.sin(ANG)); n=(-math.sin(ANG),math.cos(ANG))
def st(p): return (p[0]*a[0]+p[1]*a[1], p[0]*n[0]+p[1]*n[1])
def world(s,t): return (round(s*a[0]+t*n[0],2), round(s*a[1]+t*n[1],2))
outline = Polygon([st(p) for p in data['outline']])
cores_st = [Polygon([st(p) for p in c['polygon']]) for c in data['cores']]
coreU = unary_union(cores_st)

R = []  # (poly, type, unit)
def room(s0,s1,t0,t1,typ,u): R.append([Polygon([(s0,t0),(s1,t0),(s1,t1),(s0,t1)]),typ,u])
def poly(pts,typ,u): R.append([Polygon(pts),typ,u])

CORR = []
def corr(pts): CORR.append(Polygon(pts))
corr([(7.53,22.5),(60.95,22.5),(60.95,23.75),(7.53,23.75)])
corr([(20.54,23.75),(21.84,23.75),(21.84,25.37),(20.54,25.37)])
corr([(36.77,23.75),(38.07,23.75),(38.07,25.36),(36.77,25.36)])
corr([(53.10,23.75),(54.40,23.75),(54.40,25.31),(53.10,25.31)])
corrU = unary_union(CORR)

# WEST unit0
room(-5.21,-3.0,27.73,29.9,'kitchen',0)
room(-3.0,-1.2,27.73,29.9,'bathroom',0)
room(-1.2,2.3,27.73,29.9,'corridor',0)
room(-5.21,-1.0,29.9,34.93,'living',0)
room(-1.0,2.3,29.9,34.93,'bedroom',0)
# unit1
room(-5.21,-3.7,25.18,27.73,'bathroom',1)
room(-3.7,-1.5,25.18,27.73,'kitchen',1)
room(-1.5,0.8,25.18,27.73,'corridor',1)
room(-5.21,-1.5,18.15,25.18,'living',1)
room(-1.5,0.8,18.15,25.18,'bedroom',1)
# unit2
room(0.8,4.5,18.15,22.5,'living',2)
room(4.5,9.5,18.15,22.5,'bedroom',2)
room(0.8,4.5,22.5,25.18,'kitchen',2)
room(4.5,6.0,22.5,25.18,'bathroom',2)
room(6.0,7.53,22.5,25.18,'corridor',2)
# unit4 L (recess-west full depth hall + north-east band)
poly([(7.53,23.75),(11.0,23.75),(11.0,28.32),(7.53,28.32)],'corridor',4)
room(2.3,4.5,27.73,29.8,'kitchen',4)
room(4.5,6.3,27.73,29.8,'bathroom',4)
room(6.3,7.53,27.73,29.8,'corridor',4)
room(2.3,7.53,29.8,31.9,'bedroom',4)
room(2.3,7.53,31.9,34.93,'living',4)
# unit9 recess-east clean
room(11.0,13.0,23.75,25.6,'kitchen',9)
room(13.0,14.8,23.75,25.6,'bathroom',9)
room(14.8,16.87,23.75,25.6,'corridor',9)
room(11.0,16.87,25.6,28.32,'living',9)

# NORTH unit5
s0=22.37
room(s0,s0+2.8,23.75,26.0,'kitchen',5)
room(s0+2.8,s0+4.8,23.75,26.0,'bathroom',5)
room(s0+4.8,33.74,23.75,26.0,'corridor',5)
room(s0,s0+4.5,26.0,30.47,'living',5)
room(s0+4.5,s0+7.0,26.0,30.47,'bedroom',5)
room(s0+7.0,s0+9.5,26.0,30.47,'bedroom',5)
room(s0+9.5,33.74,26.0,30.47,'storeroom',5)
# unit6
s0=38.58
room(s0,s0+2.8,23.75,26.0,'kitchen',6)
room(s0+2.8,s0+4.8,23.75,26.0,'bathroom',6)
room(s0+4.8,48.3,23.75,26.0,'corridor',6)
room(s0,s0+4.6,26.0,30.47,'living',6)
room(s0+4.6,48.3,26.0,30.47,'bedroom',6)
room(48.3,50.03,23.75,30.47,'storeroom',6)
# unit8
room(54.98,57.2,23.75,26.0,'kitchen',8)
room(57.2,59.0,23.75,26.0,'bathroom',8)
room(59.0,60.95,23.75,26.0,'corridor',8)
room(54.98,60.95,26.0,30.47,'living',8)

# SOUTH
def big_south(s0,s1,u):
    room(s0,s0+4.6,18.15,22.5,'living',u)
    room(s0+4.6,s0+8.0,18.15,22.5,'bedroom',u)
    room(s0+8.0,s0+10.2,20.3,22.5,'kitchen',u)
    room(s0+10.2,s1,20.3,22.5,'bathroom',u)
    room(s0+8.0,s1,18.15,20.3,'corridor',u)
def small_south(s0,s1,u):
    room(s0,s1,18.15,20.6,'living',u)
    room(s0,s0+2.2,20.6,22.5,'kitchen',u)
    room(s0+2.2,s0+4.0,20.6,22.5,'bathroom',u)
    room(s0+4.0,s1,20.6,22.5,'corridor',u)
big_south(9.5,21.9,3)
big_south(21.9,34.3,7)
small_south(34.3,40.1,10)
small_south(40.1,45.9,11)
small_south(45.9,51.7,12)
small_south(51.7,57.5,13)
small_south(57.5,60.95,14)

# clip rooms to outline minus cores
for r in R:
    r[0] = r[0].intersection(outline).difference(coreU)
R = [r for r in R if r[0].area > 0.3]

# ---- build walls from shared boundaries ----
spaces = [(r[0], r[2], 'room') for r in R] + [(corrU, None, 'corr')]
walls = []  # (line_st, thickness)
def edge_key(seg):
    (x1,y1),(x2,y2) = seg
    return (round(min(x1,x2),2),round(min(y1,y2),2),round(max(x1,x2),2),round(max(y1,y2),2))
seen = {}
def add_wall(seg, th):
    k = edge_key(seg)
    if k in seen:
        seen[k][1] = max(seen[k][1], th)
    else:
        seen[k] = [seg, th]
# for each space boundary edge not on outline, find neighbor
allpolys = [r[0] for r in R] + [corrU] + cores_st
for r in R:
    p, typ, u = r
    b = p.boundary
    coords = list(b.coords) if b.geom_type=='LineString' else [c for g in b.geoms for c in g.coords]
    # iterate edges
    lines = [b] if b.geom_type=='LineString' else list(b.geoms)
    for ln in lines:
        cs = list(ln.coords)
        for i in range(len(cs)-1):
            seg = (cs[i], cs[i+1])
            mid = ((seg[0][0]+seg[1][0])/2,(seg[0][1]+seg[1][1])/2)
            if outline.boundary.distance(Point(mid)) < 0.05:
                continue  # facade
            # neighbor: sample point just outside this edge
            dx = seg[1][0]-seg[0][0]; dy = seg[1][1]-seg[0][1]
            L = math.hypot(dx,dy)
            if L < 0.05: continue
            nx, ny = -dy/L, dx/L
            # determine which side is interior of p
            testin = Point(mid[0]+nx*0.02, mid[1]+ny*0.02)
            if p.contains(testin):
                nx, ny = -nx, -ny
            nb = Point(mid[0]+nx*0.06, mid[1]+ny*0.06)
            nu = 'out'
            for q in R:
                if q[0] is p: continue
                if q[0].contains(nb):
                    nu = q[2]; break
            if nu=='out':
                if corrU.contains(nb): nu=None
                elif coreU.contains(nb): nu='core'
            if nu=='out':
                th = 0.2
            elif nu=='core':
                th = 0.2
            elif nu is None:
                th = 0.2
            elif nu==u:
                th = 0.12
            else:
                th = 0.2
            add_wall(seg, th)
# corridor boundary walls (vs cores / outline ends)
for ln in ([corrU.boundary] if corrU.boundary.geom_type=='LineString' else list(corrU.boundary.geoms)):
    cs=list(ln.coords)
    for i in range(len(cs)-1):
        seg=(cs[i],cs[i+1]); mid=((seg[0][0]+seg[1][0])/2,(seg[0][1]+seg[1][1])/2)
        if outline.boundary.distance(Point(mid))<0.05: continue
        dx=seg[1][0]-seg[0][0]; dy=seg[1][1]-seg[0][1]; L=math.hypot(dx,dy)
        if L<0.05: continue
        nx,ny=-dy/L,dx/L
        if corrU.contains(Point(mid[0]+nx*0.02,mid[1]+ny*0.02)): nx,ny=-nx,-ny
        nb=Point(mid[0]+nx*0.06,mid[1]+ny*0.06)
        if coreU.contains(nb): add_wall(seg,0.2)
        elif not corrU.contains(nb) and not any(q[0].contains(nb) for q in R):
            add_wall(seg,0.2)

walls = [(v[0],v[1]) for v in seen.values()]

# ---- doors (st coords on wall centreline) ----
doors = []  # (s,t,width,kind)
def D(s,t,w,k): doors.append((s,t,w,k))
# entrances
D(-0.2,27.73,1.0,'entrance')   # unit0 -> S3 north face (hall0 s-1.2..2.3) use s0.5
D(0.8,26.4,1.0,'entrance')     # unit1 -> S3 west face (hall1)
D(6.7,25.18,1.0,'entrance')    # unit2 -> S3 south face (hall2)
D(9.0,23.75,1.0,'entrance')    # unit4 -> corridor (recess-west hall)
D(15.8,23.75,1.0,'entrance')   # unit9 -> corridor (hall9)
D(28.0,23.75,1.0,'entrance')   # unit5 -> corridor (hall5)
D(44.0,23.75,1.0,'entrance')   # unit6 -> corridor
D(60.0,23.75,1.0,'entrance')   # unit8 -> corridor
D(19.0,22.5,1.0,'entrance')    # unit3 -> corridor (living3 north)
D(31.0,22.5,1.0,'entrance')    # unit7 -> corridor (living7)
D(39.2,22.5,1.0,'entrance')    # unit10 -> corridor (hall10)
D(45.0,22.5,1.0,'entrance')    # unit11
D(50.8,22.5,1.0,'entrance')    # unit12
D(56.6,22.5,1.0,'entrance')    # unit13
D(59.5,22.5,1.0,'entrance')    # unit14
# room doors unit0
D(-4.0,29.9,0.85,'room')  # kitchen-hall? kitchen s-5.21..-3 t27.73-29.9, hall s-1.2..2.3 ; kitchen adjacent living below? use kitchen->living
D(-2.0,29.9,0.85,'room')  # bath->living
D(0.5,29.9,0.85,'room')   # hall->bedroom
D(-2.5,29.9,0.85,'room')  # hall->living (hall s-1.2..2.3 vs living s-5.21..-1 overlap? )
# unit1
D(-2.6,25.18,0.85,'room') # kitchen->living
D(-4.5,25.18,0.85,'room') # bath->living
D(-0.3,25.18,0.85,'room') # hall->bedroom
D(-2.0,25.18,0.85,'room') # hall->living
# unit2
D(3.0,22.5,0.85,'room')   # kitchen->living
D(5.2,22.5,0.85,'room')   # bath->bedroom? bath s4.5-6 t22.5-25.18, bedroom s4.5-9.5 t18.15-22.5
D(6.7,22.5,0.85,'room')   # hall->bedroom
D(2.0,22.5,0.85,'room')   # hall? hall s6-7.53 ; living via kitchen
# unit4
D(8.0,25.5,0.85,'room')   # hall->kitchen? kitchen north-east band
D(6.9,28.0,0.85,'room')   # hall2->hall (open) use room door
D(3.4,29.8,0.85,'room')   # kitchen->bedroom
D(5.4,29.8,0.85,'room')   # bath->bedroom
D(4.0,31.9,0.85,'room')   # bedroom->living
# unit9
D(12.0,25.6,0.85,'room')  # kitchen->living
D(13.9,25.6,0.85,'room')  # bath->living
D(15.8,25.6,0.85,'room')  # hall->living
# unit5
D(s0:=23.8,26.0,0.85,'room')
D(28.0,26.0,0.85,'room')  # hall->living
D(30.5,26.0,0.85,'room')  # hall->bed1
D(32.5,26.0,0.85,'room')  # hall->bed2
D(24.0,26.0,0.85,'room')  # kitchen->living
D(26.0,26.0,0.85,'room')  # bath->living
# unit6
D(40.0,26.0,0.85,'room')
D(45.0,26.0,0.85,'room')
D(47.0,26.0,0.85,'room')
D(41.0,26.0,0.85,'room')
D(43.0,26.0,0.85,'room')
# unit8
D(56.0,26.0,0.85,'room')
D(58.0,26.0,0.85,'room')
D(60.0,26.0,0.85,'room')
# south big3 (s0=9.5)
D(15.5,20.3,0.85,'room')  # hall->kitchen? hall s17.5-21.9 t18.15-20.3 ; kitchen s17.5-19.7 t20.3-22.5
D(20.5,20.3,0.85,'room')  # hall->bath
D(16.0,20.3,0.85,'room')  # hall->living? living s9.5-14.1 ; hall s17.5+ not adjacent
D(13.0,20.3,0.85,'room')  # living->bedroom? bedroom s14.1-17.5
# south big7 (s0=21.9)
D(27.9,20.3,0.85,'room')
D(32.9,20.3,0.85,'room')
D(25.0,20.3,0.85,'room')
# south smalls: hall->living, hall->kitchen, hall->bath
for (s0,s1,u) in [(34.3,40.1,10),(40.1,45.9,11),(45.9,51.7,12),(51.7,57.5,13),(57.5,60.95,14)]:
    D(s0+1.0,20.6,0.85,'room')   # kitchen->living
    D(s0+3.0,20.6,0.85,'room')   # bath->living
    D(s1-0.9,20.6,0.85,'room')   # hall->living

# ---- labels at room centroids ----
labels = []
for p,typ,u in R:
    c = p.representative_point()
    labels.append((c.x,c.y,typ,u))
labels.append((30.0,23.1,'corridor',None))

# ---- transform & emit ----
out = {'facade':0.3, 'walls':[], 'labels':[], 'doors':[]}
for seg,th in walls:
    path = [world(*seg[0]), world(*seg[1])]
    out['walls'].append({'path':path,'thickness':round(th,2)})
for s,t,typ,u in labels:
    w = world(s,t)
    lab = {'at':list(w),'type':typ}
    if u is not None: lab['unit']=u
    out['labels'].append(lab)
for s,t,w,k in doors:
    out['doors'].append({'at':list(world(s,t)),'width':w,'kind':k})
json.dump(out, open('layout.json','w'))
print('walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))

# render
layers=[(outline,(240,240,240))]
import hashlib
cols={}
for p,typ,u in R:
    if u is None: col=(255,230,150)
    else:
        h=int(hashlib.md5(str(u).encode()).hexdigest(),16)
        col=(180+(h%60),180+((h//7)%60),180+((h//13)%60))
    layers.append((p,col))
for c in cores_st: layers.append((c,(200,80,80)))
for seg,th in walls:
    layers.append((LineString([seg[0],seg[1]]).buffer(th/2),(40,40,40)))
x0,y0,x1,y1=outline.bounds
render('layout.png',layers,(x0-1,y0-1,x1+1,y1+1),scale=14)
# area report
from collections import defaultdict
ua=defaultdict(float)
for p,typ,u in R:
    if u is not None and typ!='balcony': ua[u]+=p.area
print('unit net-ish areas (polygon):')
for u in sorted(ua): print(' unit',u,round(ua[u],1))
print('corridor area', round(corrU.area,1))
