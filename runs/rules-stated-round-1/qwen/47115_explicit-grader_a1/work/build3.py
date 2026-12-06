import json, math, hashlib
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from render import render
data = json.load(open('input.json'))
ANG = math.radians(-16.22)
a=(math.cos(ANG),math.sin(ANG)); n=(-math.sin(ANG),math.cos(ANG))
def st(p): return (p[0]*a[0]+p[1]*a[1], p[0]*n[0]+p[1]*n[1])
def world(s,t): return (round(s*a[0]+t*n[0],2), round(s*a[1]+t*n[1],2))
outline = Polygon([st(p) for p in data['outline']])
cores_st = [Polygon([st(p) for p in c['polygon']]) for c in data['cores']]
coreU = unary_union(cores_st)
R=[]
def room(s0,s1,t0,t1,typ,u): R.append([Polygon([(s0,t0),(s1,t0),(s1,t1),(s0,t1)]),typ,u])
def poly(pts,typ,u): R.append([Polygon(pts),typ,u])
CORR=[]
def corr(pts): CORR.append(Polygon(pts))
# corridor t[22.71,23.91] clear 1.2, s[8.09,60.95]
corr([(8.09,22.71),(60.95,22.71),(60.95,23.91),(8.09,23.91)])
corr([(20.54,23.91),(21.84,23.91),(21.84,25.37),(20.54,25.37)])
corr([(36.77,23.91),(38.07,23.91),(38.07,25.36),(36.77,25.36)])
corr([(53.10,23.91),(54.40,23.91),(54.40,25.31),(53.10,25.31)])
corrU=unary_union(CORR)
# WEST unit5 north band whole (3.5 room)
room(-5.21,-2.6,27.73,30.0,'kitchen',5)
room(-2.6,-0.6,27.73,30.0,'bathroom',5)
room(-0.6,7.53,27.73,30.0,'corridor',5)
room(-5.21,-1.0,30.0,35.73,'living',5)
room(-1.0,2.0,30.0,35.73,'bedroom',5)
room(2.0,5.0,30.0,35.73,'bedroom',5)
room(5.0,7.53,30.0,35.73,'storeroom',5)
# unit4 west-of-S3 t18.15-27.73 (2.5)
room(-5.21,-3.6,25.18,27.73,'bathroom',4)
room(-3.6,-1.4,25.18,27.73,'kitchen',4)
room(-1.4,0.8,25.18,27.73,'corridor',4)
room(-5.21,-1.6,18.15,25.18,'living',4)
room(-1.6,0.8,18.15,25.18,'bedroom',4)
# unit8 south-west (1.5)
room(0.8,4.6,18.15,21.0,'living',8)
room(4.6,7.53,18.15,21.0,'corridor',8)
room(0.8,3.0,21.0,25.18,'kitchen',8)
room(3.0,4.8,21.0,25.18,'bathroom',8)
room(4.8,7.53,21.0,25.18,'corridor',8)
# recess unit9 (1.5)
room(7.53,9.6,23.91,25.9,'kitchen',9)
room(9.6,11.4,23.91,25.9,'bathroom',9)
room(11.4,16.87,23.91,25.9,'corridor',9)
room(7.53,16.87,25.9,28.32,'living',9)
# NORTH unit6 S1-S2 (2.5)
s0=22.37
room(s0,s0+2.7,23.91,26.1,'kitchen',6)
room(s0+2.7,s0+4.6,23.91,26.1,'bathroom',6)
room(s0+4.6,32.36,23.91,26.1,'corridor',6)
room(s0,s0+4.6,26.1,30.47,'living',6)
room(s0+4.6,32.36,26.1,30.47,'bedroom',6)
room(32.36,33.74,23.91,30.47,'balcony',6)
# unit3 S2-S4 (2.5)
s0=38.58
room(s0,s0+2.7,23.91,26.1,'kitchen',3)
room(s0+2.7,s0+4.6,23.91,26.1,'bathroom',3)
room(s0+4.6,47.7,23.91,26.1,'corridor',3)
room(s0,s0+4.6,26.1,30.47,'living',3)
room(s0+4.6,47.7,26.1,30.47,'bedroom',3)
room(47.7,50.03,23.91,30.47,'balcony',3)
# E-S4 unit10 north (1.5)
room(54.98,57.1,23.91,26.1,'kitchen',10)
room(57.1,58.9,23.91,26.1,'bathroom',10)
room(58.9,60.95,23.91,26.1,'corridor',10)
room(54.98,60.95,26.1,30.47,'living',10)
# E-S4 unit11 south (1.5)
room(54.98,60.95,18.15,20.7,'living',11)
room(54.98,57.1,20.7,22.71,'kitchen',11)
room(57.1,58.9,20.7,22.71,'bathroom',11)
room(58.9,60.95,20.7,22.71,'corridor',11)
# SOUTH big units t18.15-22.71 depth4.56
def big_south(s0,s1,u):
    room(s0,s0+4.7,18.15,22.71,'living',u)
    room(s0+4.7,s0+8.1,18.15,22.71,'bedroom',u)
    room(s0+8.1,s0+10.3,20.5,22.71,'kitchen',u)
    room(s0+10.3,s1,20.5,22.71,'bathroom',u)
    room(s0+8.1,s1,18.15,20.5,'corridor',u)
def small_south(s0,s1,u):
    room(s0,s1,18.15,20.7,'living',u)
    room(s0,s0+2.2,20.7,22.71,'kitchen',u)
    room(s0+2.2,s0+4.0,20.7,22.71,'bathroom',u)
    room(s0+4.0,s1,20.7,22.71,'corridor',u)
big_south(8.09,19.93,0)
big_south(19.93,31.77,1)
big_south(31.77,43.61,2)
small_south(43.61,49.41,12)
small_south(49.41,55.21,13)
small_south(55.21,60.95,14)
for r in R: r[0]=r[0].intersection(outline).difference(coreU)
R=[r for r in R if r[0].area>0.3]
seen={}
def ek(seg):
    (x1,y1),(x2,y2)=seg
    return (round(min(x1,x2),2),round(min(y1,y2),2),round(max(x1,x2),2),round(max(y1,y2),2))
def addw(seg,th):
    k=ek(seg)
    if k in seen: seen[k][1]=max(seen[k][1],th)
    else: seen[k]=[seg,th]
for p,typ,u in R:
    b=p.boundary
    lines=[b] if b.geom_type=='LineString' else list(b.geoms)
    for ln in lines:
        cs=list(ln.coords)
        for i in range(len(cs)-1):
            seg=(cs[i],cs[i+1]); mid=((seg[0][0]+seg[1][0])/2,(seg[0][1]+seg[1][1])/2)
            if outline.boundary.distance(Point(mid))<0.05: continue
            dx=seg[1][0]-seg[0][0]; dy=seg[1][1]-seg[0][1]; L=math.hypot(dx,dy)
            if L<0.05: continue
            nx,ny=-dy/L,dx/L
            if p.contains(Point(mid[0]+nx*0.02,mid[1]+ny*0.02)): nx,ny=-nx,-ny
            nb=Point(mid[0]+nx*0.06,mid[1]+ny*0.06)
            nu='out'
            for q in R:
                if q[0] is p: continue
                if q[0].contains(nb): nu=q[2]; break
            if nu=='out':
                if corrU.contains(nb): nu=None
                elif coreU.contains(nb): nu='core'
            th=0.12 if (nu==u) else 0.2
            addw(seg,th)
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
        if coreU.contains(nb) or (not corrU.contains(nb) and not any(q[0].contains(nb) for q in R)):
            addw(seg,0.2)
walls=[(v[0],v[1]) for v in seen.values()]
doors=[]
def D(s,t,w,k): doors.append((s,t,w,k))
# entrances
D(3.0,27.73,1.0,'entrance')   # unit5 -> S3 north face (hall5)
D(0.8,26.4,1.0,'entrance')    # unit4 -> S3 west face (hall4)
D(6.0,25.18,1.0,'entrance')   # unit8 -> S3 south face (hall8)
D(13.0,23.91,1.0,'entrance')  # unit9 -> corridor
D(28.0,23.91,1.0,'entrance')  # unit6 -> corridor
D(43.0,23.91,1.0,'entrance')  # unit3 -> corridor
D(60.0,23.91,1.0,'entrance')  # unit10 -> corridor
D(14.0,22.71,1.0,'entrance')  # unit0 -> corridor (living0)
D(26.0,22.71,1.0,'entrance')  # unit1
D(38.0,22.71,1.0,'entrance')  # unit2
D(48.5,22.71,1.0,'entrance')  # unit12
D(54.3,22.71,1.0,'entrance')  # unit13
D(60.0,22.71,1.0,'entrance')  # unit14
D(60.0,22.71,1.0,'entrance')  # unit11 (E-S4 south) - fix pos
# room doors unit5
D(-4.0,30.0,0.85,'room')
D(-1.6,30.0,0.85,'room')
D(0.5,30.0,0.85,'room')
D(3.5,30.0,0.85,'room')
D(6.2,30.0,0.85,'room')
D(-3.9,27.73,0.85,'room')  # kitchen-hall? kitchen t27.73-30 hall t27.73-30 share s-2.6
D(-1.6,28.8,0.85,'room')
# unit4
D(-2.5,25.18,0.85,'room')
D(-4.4,25.18,0.85,'room')
D(-0.3,25.18,0.85,'room')
D(-2.0,25.18,0.85,'room')
# unit8
D(2.0,21.0,0.85,'room')
D(3.9,21.0,0.85,'room')
D(6.0,21.0,0.85,'room')
D(2.7,21.0,0.85,'room')
# unit9
D(8.5,25.9,0.85,'room')
D(10.5,25.9,0.85,'room')
D(13.0,25.9,0.85,'room')
# unit6
D(24.0,26.1,0.85,'room')
D(28.0,26.1,0.85,'room')
D(30.5,26.1,0.85,'room')
D(26.0,26.1,0.85,'room')
# unit3
D(40.0,26.1,0.85,'room')
D(44.0,26.1,0.85,'room')
D(46.5,26.1,0.85,'room')
D(42.0,26.1,0.85,'room')
# unit10
D(56.0,26.1,0.85,'room')
D(58.0,26.1,0.85,'room')
D(60.0,26.1,0.85,'room')
# unit11
D(56.0,20.7,0.85,'room')
D(58.0,20.7,0.85,'room')
D(60.0,20.7,0.85,'room')
# south bigs
for s0,u in [(8.09,0),(19.93,1),(31.77,2)]:
    D(s0+2.3,20.5,0.85,'room')   # living-hall? hall s0+8.1.. ; living s0..s0+4.7
    D(s0+6.4,20.5,0.85,'room')   # bedroom-hall
    D(s0+9.2,20.5,0.85,'room')   # kitchen-hall
    D(s0+11.0,20.5,0.85,'room')  # bath-hall
    D(s0+4.7,21.5,0.85,'room')   # living-bedroom? no
# south smalls
for s0,s1,u in [(43.61,49.41,12),(49.41,55.21,13),(55.21,60.95,14)]:
    D(s0+1.1,20.7,0.85,'room')
    D(s0+3.1,20.7,0.85,'room')
    D(s1-0.9,20.7,0.85,'room')
labels=[]
for p,typ,u in R:
    c=p.representative_point(); labels.append((c.x,c.y,typ,u))
labels.append((30.0,23.3,'corridor',None))
out={'facade':0.3,'walls':[],'labels':[],'doors':[]}
for seg,th in walls: out['walls'].append({'path':[world(*seg[0]),world(*seg[1])],'thickness':round(th,2)})
for s,t,typ,u in labels:
    lab={'at':list(world(s,t)),'type':typ}
    if u is not None: lab['unit']=u
    out['labels'].append(lab)
for s,t,w,k in doors: out['doors'].append({'at':list(world(s,t)),'width':w,'kind':k})
json.dump(out,open('layout.json','w'))
from collections import defaultdict
ua=defaultdict(float)
for p,typ,u in R:
    if u is not None and typ!='balcony': ua[u]+=p.area
print('poly net-ish:',{u:round(ua[u],1) for u in sorted(ua)})
print('corridor',round(corrU.area,1),'walls',len(walls),'doors',len(doors))
layers=[(outline,(240,240,240))]
for p,typ,u in R:
    h=int(hashlib.md5(str(u).encode()).hexdigest(),16)
    layers.append((p,(150+(h%90),150+((h//7)%90),150+((h//13)%90))))
for c in cores_st: layers.append((c,(200,80,80)))
for seg,th in walls: layers.append((LineString([seg[0],seg[1]]).buffer(th/2),(30,30,30)))
x0,y0,x1,y1=outline.bounds
render('layout3.png',layers,(x0-1,y0-1,x1+1,y1+1),scale=14)
