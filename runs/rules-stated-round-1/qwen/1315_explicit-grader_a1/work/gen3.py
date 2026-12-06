import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
from collections import defaultdict

d=json.load(open('/home/agent/work/input.json'))
OUT=Polygon(d['outline']); CORES=[Polygon(c['polygon']) for c in d['cores']]
FAC=0.30; TH=3.6; CEN=(12.0,12.0); TI=0.12; TU=0.15
FREE=affinity.rotate(OUT.buffer(-FAC),-TH,origin=CEN)
CORES_D=[affinity.rotate(c,-TH,origin=CEN) for c in CORES]
FREE=FREE.difference(unary_union(CORES_D))
def rot(p):
    a=math.radians(TH); x=p[0]-CEN[0]; y=p[1]-CEN[1]
    return (CEN[0]+x*math.cos(a)-y*math.sin(a), CEN[1]+x*math.sin(a)+y*math.cos(a))

R=[]
def room(u,t,x0,y0,x1,y1,group=None,lab=None): R.append([u,t,box(x0,y0,x1,y1),group,lab])
# ---- u0 (68) left-low ----
room(0,'bedroom',2.0,12.2,6.5,15.5,lab=(4.4,13.8))
room(0,'bedroom',2.0,15.5,6.5,19.6,lab=(4.4,17.6))
room(0,'corridor',6.5,12.2,13.5,13.1,'h',lab=(7.5,12.6))
room(0,'kitchen',6.5,13.1,9.46,16.5,lab=(8.0,14.8))
room(0,'bathroom',9.46,13.1,12.34,16.5,lab=(10.9,14.8))
room(0,'corridor',12.34,13.1,13.5,16.5,'h')
room(0,'living',6.5,16.5,13.5,19.6,lab=(10.0,18.0))
# ---- u2 (63) left-up ----
room(2,'bedroom',2.0,19.6,5.56,23.4,lab=(3.8,21.4))
room(2,'living',2.0,23.4,5.56,27.7,lab=(3.8,25.4))
room(2,'storeroom',5.56,19.6,7.56,21.94,lab=(6.5,20.7))
room(2,'bathroom',5.56,21.94,7.56,23.94,lab=(6.5,22.9))
room(2,'corridor',7.56,19.6,9.44,25.8,'h',lab=(8.5,24.7))
room(2,'corridor',5.56,23.94,7.56,25.8,'h')
room(2,'bedroom',9.44,19.6,13.5,23.5,lab=(11.2,21.4))
room(2,'kitchen',9.44,23.5,13.5,25.8,lab=(11.2,24.6))
room(2,'balcony',8.34,25.8,13.5,30.07,lab=(10.5,28.0))
# ---- u4 (66) bend ----
room(4,'living',2.0,5.5,5.0,11.0,'L',lab=(3.8,8.0))
room(4,'living',5.0,9.3,10.2,11.0,'L')
room(4,'bedroom',5.0,2.0,7.8,6.7,lab=(6.4,4.5))
room(4,'bedroom',8.8,2.0,11.2,6.7,lab=(10.0,4.5))
room(4,'corridor',7.8,2.0,8.8,9.3,'h',lab=(8.3,8.7))
room(4,'corridor',5.0,8.2,11.2,9.3,'h')
room(4,'kitchen',5.0,6.7,7.8,8.2,lab=(6.4,7.4))
room(4,'bathroom',8.8,6.7,11.2,8.2,lab=(10.0,7.4))
# ---- u6 (70) bottom-mid ----
room(6,'bedroom',12.6,0.0,16.06,5.66,lab=(14.3,3.0))
room(6,'bedroom',16.06,0.0,19.0,5.66,lab=(17.5,3.0))
room(6,'living',19.0,0.0,24.5,6.66,'L',lab=(22.0,4.0))
room(6,'living',19.0,6.66,22.0,9.5,'L')
room(6,'kitchen',12.6,5.66,14.94,7.88,lab=(13.7,6.7))
room(6,'corridor',14.94,5.66,16.56,9.5,'h',lab=(15.75,8.7))
room(6,'bathroom',16.56,5.66,19.0,7.88,lab=(18.0,6.7))
room(6,'corridor',12.6,7.88,14.94,9.5,'h')
room(6,'corridor',16.56,7.88,19.0,9.5,'h')
# ---- u3 (71) right-wrap ----
room(3,'bedroom',24.5,0.0,27.5,5.46,lab=(26.0,3.0))
room(3,'corridor',24.5,5.46,27.5,7.0,'h',lab=(26.0,6.2))
room(3,'bathroom',24.5,7.0,27.5,9.5,lab=(26.0,8.3))
room(3,'corridor',27.5,0.0,28.5,7.0,'h')
room(3,'kitchen',28.5,0.0,30.6,4.84,lab=(29.5,3.0))
room(3,'corridor',28.5,4.84,30.6,5.44,'h')
room(3,'living',30.6,1.9,34.0,6.0,lab=(32.3,4.0))
room(3,'bedroom',34.0,1.9,39.5,6.0,lab=(37.0,4.0))
# ---- u1 (70) right-top ----
room(1,'corridor',30.6,6.0,32.5,11.3,lab=(31.5,9.0))
room(1,'bathroom',33.06,6.0,35.46,8.5,lab=(34.2,7.2))
room(1,'kitchen',33.06,8.5,35.46,10.5,lab=(34.2,9.5))
room(1,'bedroom',35.46,6.0,39.5,10.5,lab=(37.5,8.0))
room(1,'living',33.06,10.5,39.5,14.5,lab=(36.5,12.5))
room(1,'bedroom',27.9,11.3,33.06,14.5,lab=(30.5,12.8))
# ---- u5 (76) top-left 4.5R ----
room(5,'living',1.0,30.07,3.44,37.9,'L',lab=(2.2,33.0))
room(5,'living',3.44,30.07,6.14,31.74,'L')
room(5,'bedroom',3.44,33.0,6.14,37.9,lab=(4.8,35.3))
room(5,'bedroom',6.14,33.0,8.84,37.9,lab=(7.5,35.3))
room(5,'bedroom',8.84,33.0,13.5,37.9,lab=(10.5,35.3))
room(5,'corridor',3.44,31.74,13.5,33.0,lab=(7.5,32.4))
room(5,'kitchen',6.14,30.07,8.36,31.74,lab=(7.2,30.9))
room(5,'bathroom',8.36,30.07,10.06,31.74,lab=(9.2,30.9))
room(5,'bathroom',10.06,30.07,11.5,31.74,lab=(10.8,30.9))
room(5,'storeroom',11.5,30.07,13.5,31.74,lab=(12.5,30.9))
# ---- public ----
room(None,'corridor',2.0,11.0,12.2,12.2,lab=(6.0,11.6))
room(None,'corridor',11.2,2.0,12.6,9.5,lab=(11.9,5.5))

groups=defaultdict(list)
for i,(u,t,g,gr,lab) in enumerate(R):
    gg=g.intersection(FREE)
    key=(u,gr) if gr is not None else ('solo',i)
    groups[key].append((t,gg,lab))
rooms=[]
for key,items in groups.items():
    t=items[0][0]; u=key[0] if key[0]!='solo' else R[key[1]][0]
    lab=next((l for _,_,l in items if l),None)
    polys=[g for _,g,_ in items if not g.is_empty]
    if not polys: continue
    merged=unary_union(polys)
    for p in getattr(merged,'geoms',[merged]):
        if p.geom_type=='Polygon' and p.area>0.5:
            rooms.append([u,t,p,lab])

def seg_key(a,b):
    a=tuple(round(v,3) for v in a); b=tuple(round(v,3) for v in b)
    return tuple(sorted([a,b]))
segs={}
FACLINE=affinity.rotate(OUT,-TH,origin=CEN).boundary
for u,t,p,lab in rooms:
    cs=list(p.exterior.coords)
    for a,b in zip(cs[:-1],cs[1:]):
        if math.hypot(b[0]-a[0],b[1]-a[1])<0.05: continue
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        if FACLINE.distance(Point(mid))<0.02: continue
        if any(c.boundary.distance(Point(mid))<0.02 for c in CORES_D): continue
        segs.setdefault(seg_key(a,b),[a,b])
def side_unit(mid,n):
    q=Point(mid[0]+n[0]*0.06,mid[1]+n[1]*0.06)
    for u,t,p,lab in rooms:
        if p.contains(q): return u
    return 'out'
walls=[]
for k,(a,b) in segs.items():
    mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); n=(-dy/L,dx/L)
    u1=side_unit(mid,n); u2=side_unit(mid,(-n[0],-n[1]))
    t=TI if (u1==u2 and u1 not in (None,'out')) else TU
    walls.append(([rot(a),rot(b)],t))
def RW(path,t): walls.append((path,t))
RW([(11.19,9.25),(12.47,9.31),(12.82,9.56)],TU)
RW([(10.37,10.0),(10.24,10.64),(10.28,11.04),(10.35,11.28),(10.91,11.91)],TU)
RW([(10.91,11.91),(11.18,12.04),(11.59,12.16),(12.12,12.14),(12.13,12.12),(13.2,12.7)],TU)
RW([(13.15,10.24),(14.05,10.74)],TU)
RW([(0.6,29.08),(0.96,29.37),(1.32,29.5),(1.63,29.56),(2.42,29.62),(4.94,29.51),(4.93,29.63),(7.11,29.8)],TU)
RW([(1.58,27.1),(2.54,27.17),(5.15,27.4),(6.42,27.36),(6.4,27.21),(6.54,25.48)],TU)
RW([(6.54,25.48),(7.48,25.57)],TU)
RW([(7.48,25.57),(7.34,27.3),(7.31,27.3),(7.11,29.8)],TU)
RW([(28.87,6.53),(28.66,10.75),(28.61,10.76),(28.04,10.73)],TU)
RW([(28.87,6.53),(30.98,6.62)],TU)
RW([(30.98,6.62),(30.7,12.31),(30.69,12.44)],TU)
RW([(30.69,12.44),(27.95,12.31)],TU)
RW([(28.04,10.73),(28.03,10.76),(27.95,12.31)],TU)

labels=[]
for u,t,p,lab in rooms:
    rp=p.representative_point(); pt=(rp.x,rp.y)
    labels.append((rot(pt),t,u))
doors=[]
def D(pt,w,k): doors.append((rot(pt),w,k))
def RD(pt,w,k): doors.append((pt,w,k))
# u0
D((7.2,12.2),1.0,'entrance'); D((6.5,12.6),0.85,'room'); D((6.5,17.5),0.85,'room')
D((8.0,13.1),0.85,'room'); D((10.9,13.1),0.85,'room'); D((12.7,16.5),0.85,'room')
# u2
RD((7.0,25.53),1.0,'entrance'); D((5.56,24.7),0.85,'room'); D((3.5,23.4),0.85,'room')
D((9.44,21.5),0.85,'room'); D((9.44,24.6),0.85,'room'); D((7.56,22.9),0.85,'room')
D((7.56,20.7),0.85,'room'); D((10.0,25.8),0.9,'room')
# u4 bend
D((11.2,8.7),1.0,'entrance'); D((7.8,4.5),0.85,'room'); D((8.8,4.5),0.85,'room')
D((6.4,8.2),0.85,'room'); D((10.0,8.2),0.85,'room'); D((8.3,9.3),0.85,'room')
# u6 bottom-mid
D((12.6,8.5),1.0,'entrance'); D((15.5,5.66),0.85,'room'); D((19.0,3.0),0.85,'room')
D((13.7,7.88),0.85,'room'); D((18.0,7.88),0.85,'room'); D((19.0,8.5),0.85,'room')
# u3 right-wrap
RD((28.85,6.2),1.0,'entrance'); D((27.5,3.0),0.85,'room'); D((26.0,7.0),0.85,'room')
D((29.5,4.84),0.85,'room'); D((30.6,5.1),0.85,'room'); D((34.0,4.0),0.85,'room')
# u1 right-top
RD((30.83,9.5),1.0,'entrance'); D((32.5,7.2),0.85,'room'); D((32.5,9.5),0.85,'room')
D((37.0,10.5),0.85,'room'); D((33.06,11.0),0.85,'room'); D((32.0,11.3),0.85,'room')
# u5 top-left
RD((2.5,29.61),1.0,'entrance'); D((3.44,32.4),0.85,'room'); D((4.8,33.0),0.85,'room')
D((7.5,33.0),0.85,'room'); D((10.5,33.0),0.85,'room'); D((7.2,31.74),0.85,'room')
D((9.2,31.74),0.85,'room'); D((10.8,31.74),0.85,'room'); D((12.5,31.74),0.85,'room')

def r2(p): return [round(p[0],2),round(p[1],2)]
layout={"facade":FAC,
 "walls":[{"path":[r2(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[({"at":r2(p),"type":t} if u is None else {"at":r2(p),"type":t,"unit":u}) for p,t,u in labels],
 "doors":[{"at":r2(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(layout,open('/home/agent/work/layout.json','w'))
print('rooms',len(rooms),'walls',len(walls),'labels',len(labels),'doors',len(doors))
