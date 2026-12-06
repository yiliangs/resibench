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
# corridor: main t[22.71,23.91] at cores/ends; mid t[23.91,25.11] between cores
corr([(7.0,22.71),(22.37,22.71),(22.37,23.91),(7.0,23.91)])
corr([(22.37,23.91),(33.74,23.91),(33.74,25.11),(22.37,25.11)])
corr([(33.74,22.71),(38.58,22.71),(38.58,23.91),(33.74,23.91)])
corr([(38.58,23.91),(50.03,23.91),(50.03,25.11),(38.58,25.11)])
corr([(50.03,22.71),(60.95,22.71),(60.95,23.91),(50.03,23.91)])
# pockets east of elevators to stairs
corr([(20.54,23.91),(21.84,23.91),(21.84,25.37),(20.54,25.37)])
corr([(36.77,23.91),(38.07,23.91),(38.07,25.36),(36.77,25.36)])
corr([(53.10,23.91),(54.40,23.91),(54.40,25.31),(53.10,25.31)])
corrU=unary_union(CORR)
# WEST
room(-5.21,-3.0,27.73,29.9,'kitchen',0)
room(-3.0,-1.2,27.73,29.9,'bathroom',0)
room(-1.2,2.3,27.73,29.9,'corridor',0)
room(-5.21,-1.0,29.9,34.93,'living',0)
room(-1.0,2.3,29.9,34.93,'bedroom',0)
room(-5.21,-3.7,25.18,27.73,'bathroom',1)
room(-3.7,-1.5,25.18,27.73,'kitchen',1)
room(-1.5,0.8,25.18,27.73,'corridor',1)
room(-5.21,-1.5,18.15,25.18,'living',1)
room(-1.5,0.8,18.15,25.18,'bedroom',1)
room(0.8,4.5,18.15,22.71,'living',2)
room(4.5,9.5,18.15,22.71,'bedroom',2)
room(0.8,4.5,22.71,25.18,'kitchen',2)
room(4.5,6.0,22.71,25.18,'bathroom',2)
room(6.0,7.53,22.71,25.18,'corridor',2)
# recess unit8
room(7.53,9.6,23.91,25.9,'kitchen',8)
room(9.6,11.4,23.91,25.9,'bathroom',8)
room(11.4,16.87,23.91,25.9,'corridor',8)
room(7.53,16.87,25.9,28.32,'living',8)
# S1-S2 north unit3 (t25.11-30.47), south unit5 (t18.15-23.91)
s0=22.37
room(s0,s0+2.6,25.11,27.3,'kitchen',3)
room(s0+2.6,s0+4.5,25.11,27.3,'bathroom',3)
room(s0+4.5,33.74,25.11,27.3,'corridor',3)
room(s0,s0+4.6,27.3,30.47,'living',3)
room(s0+4.6,s0+8.0,27.3,30.47,'bedroom',3)
room(s0+8.0,33.74,27.3,30.47,'storeroom',3)
# unit5 south deep (3.5 room) t18.15-23.91
room(s0,s0+4.6,18.15,21.0,'living',5)
room(s0+4.6,s0+7.1,18.15,21.0,'bedroom',5)
room(s0+7.1,s0+9.6,18.15,21.0,'bedroom',5)
room(s0+9.6,33.74,18.15,21.0,'corridor',5)
room(s0,s0+2.6,21.0,23.91,'kitchen',5)
room(s0+2.6,s0+4.6,21.0,23.91,'bathroom',5)
room(s0+4.6,33.74,21.0,23.91,'corridor',5)
# S2-S4 north unit4, south unit6
s0=38.58
room(s0,s0+2.6,25.11,27.3,'kitchen',4)
room(s0+2.6,s0+4.5,25.11,27.3,'bathroom',4)
room(s0+4.5,50.03,25.11,27.3,'corridor',4)
room(s0,s0+4.6,27.3,30.47,'living',4)
room(s0+4.6,s0+8.0,27.3,30.47,'bedroom',4)
room(s0+8.0,50.03,27.3,30.47,'storeroom',4)
room(s0,s0+4.6,18.15,21.0,'living',6)
room(s0+4.6,s0+8.0,18.15,21.0,'bedroom',6)
room(s0+8.0,50.03,18.15,21.0,'corridor',6)
room(s0,s0+2.6,21.0,23.91,'kitchen',6)
room(s0+2.6,s0+4.6,21.0,23.91,'bathroom',6)
room(s0+4.6,50.03,21.0,23.91,'corridor',6)
# E-S4 north unit9, south unit13
room(54.98,57.0,23.91,26.0,'kitchen',9)
room(57.0,58.8,23.91,26.0,'bathroom',9)
room(58.8,60.95,23.91,26.0,'corridor',9)
room(54.98,60.95,26.0,30.47,'living',9)
# south shallow at cores/ends: unit7 big (west end s7-17.66? recess north there) -> place unit7 at S1 core south s17.66-22.37? too narrow.
# south shallow units t18.15-22.71
def small_south(s0,s1,u):
    room(s0,s1,18.15,20.7,'living',u)
    room(s0,s0+2.2,20.7,22.71,'kitchen',u)
    room(s0+2.2,s0+4.0,20.7,22.71,'bathroom',u)
    room(s0+4.0,s1,20.7,22.71,'corridor',u)
# unit7 big south shallow at west end s9.5-21.34 (S1 core south overlaps? S1 t25+ so ok)
room(9.5,14.1,18.15,22.71,'living',7)
room(14.1,17.5,18.15,22.71,'bedroom',7)
room(17.5,19.7,20.5,22.71,'kitchen',7)
room(19.7,21.9,20.5,22.71,'bathroom',7)
room(17.5,21.9,18.15,20.5,'corridor',7)
small_south(21.9,28.0,10)   # S1 core south
small_south(33.74,39.8,11)  # S2 core south (overlaps S2-S4 south unit6? unit6 s38.58-50 deep) -> conflict
small_south(50.03,56.1,12)  # S4 core south
small_south(56.1,60.95,14)  # east end
# unit13 E-S4 south
room(54.98,60.95,18.15,20.7,'living',13)
room(54.98,57.0,20.7,22.71,'kitchen',13)
room(57.0,58.8,20.7,22.71,'bathroom',13)
room(58.8,60.95,20.7,22.71,'corridor',13)
for r in R: r[0]=r[0].intersection(outline).difference(coreU)
R=[r for r in R if r[0].area>0.3]
# walls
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
D(0.5,27.73,1.0,'entrance')
D(0.8,26.4,1.0,'entrance')
D(6.7,25.18,1.0,'entrance')
D(13.0,23.91,1.0,'entrance')   # unit8 recess -> corridor
D(28.0,25.11,1.0,'entrance')   # unit3 -> corridor mid
D(28.0,23.91,1.0,'entrance')   # unit5 -> corridor mid (south unit north face 23.91)
D(44.0,25.11,1.0,'entrance')
D(44.0,23.91,1.0,'entrance')
D(60.0,23.91,1.0,'entrance')   # unit9
D(19.0,22.71,1.0,'entrance')   # unit7
D(25.0,22.71,1.0,'entrance')   # unit10
D(36.0,22.71,1.0,'entrance')   # unit11
D(53.0,22.71,1.0,'entrance')   # unit12
D(58.5,22.71,1.0,'entrance')   # unit14
D(58.5,22.71,1.0,'entrance')   # unit13 (dup fix later)
labels=[]
for p,typ,u in R:
    c=p.representative_point(); labels.append((c.x,c.y,typ,u))
labels.append((30.0,24.5,'corridor',None))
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
    if u is not None: ua[u]+=p.area
print('poly areas:',{u:round(ua[u],1) for u in sorted(ua)})
print('corridor',round(corrU.area,1),'walls',len(walls))
layers=[(outline,(240,240,240))]
for p,typ,u in R:
    h=int(hashlib.md5(str(u).encode()).hexdigest(),16)
    layers.append((p,(150+(h%90),150+((h//7)%90),150+((h//13)%90))))
for c in cores_st: layers.append((c,(200,80,80)))
for seg,th in walls: layers.append((LineString([seg[0],seg[1]]).buffer(th/2),(30,30,30)))
x0,y0,x1,y1=outline.bounds
render('layout2.png',layers,(x0-1,y0-1,x1+1,y1+1),scale=14)
