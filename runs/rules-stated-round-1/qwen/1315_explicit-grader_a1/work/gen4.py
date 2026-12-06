import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
from collections import defaultdict

d=json.load(open('/home/agent/work/input.json'))
OUT=Polygon(d['outline']); CORES=[Polygon(c['polygon']) for c in d['cores']]
FAC=0.15; TH=3.6; CEN=(12.0,12.0); TI=0.08; TU=0.10
FREE=affinity.rotate(OUT.buffer(-FAC),-TH,origin=CEN)
CORES_D=[affinity.rotate(c,-TH,origin=CEN) for c in CORES]
FREE=FREE.difference(unary_union(CORES_D))
def rot(p):
    a=math.radians(TH); x=p[0]-CEN[0]; y=p[1]-CEN[1]
    return (CEN[0]+x*math.cos(a)-y*math.sin(a), CEN[1]+x*math.sin(a)+y*math.cos(a))
R=[]
def room(u,t,x0,y0,x1,y1,group=None): R.append([u,t,box(x0,y0,x1,y1),group])
# u0 (68) left-low
room(0,'bedroom',2.0,12.2,6.5,16.0); room(0,'bedroom',2.0,16.0,6.5,19.6)
room(0,'corridor',6.5,12.2,13.5,13.1,'h'); room(0,'kitchen',6.5,13.1,9.46,16.5)
room(0,'bathroom',9.46,13.1,12.34,16.5); room(0,'corridor',12.34,13.1,13.5,16.5,'h')
room(0,'living',6.5,16.5,13.5,19.6)
# u2 (63) bend
room(2,'living',2.0,5.5,4.5,11.0,'L'); room(2,'living',4.5,9.3,10.2,11.0,'L')
room(2,'bedroom',4.5,2.0,7.8,6.7); room(2,'bedroom',8.5,2.0,11.2,6.7)
room(2,'corridor',7.8,2.0,8.5,9.3,'h'); room(2,'corridor',4.5,8.2,11.2,9.3,'h')
room(2,'kitchen',4.5,6.7,7.8,8.2); room(2,'bathroom',8.5,6.7,11.2,8.2)
# u4 (66) left-up
room(4,'bedroom',2.0,19.6,6.0,23.4); room(4,'living',2.0,23.4,6.0,27.7,'L')
room(4,'living',6.0,25.8,7.56,27.7,'L')
room(4,'storeroom',6.0,19.6,7.56,21.94); room(4,'bathroom',6.0,21.94,7.56,23.94)
room(4,'corridor',7.56,19.6,9.44,25.8,'h'); room(4,'corridor',6.0,23.94,7.56,25.8,'h')
room(4,'bedroom',9.44,19.6,13.5,23.5); room(4,'kitchen',9.44,23.5,13.5,25.8)
room(4,'balcony',8.34,25.8,13.5,30.07)
# u6 (70) top-left 3.5R
room(6,'living',1.0,30.07,7.0,31.74,'L'); room(6,'living',1.0,31.74,4.0,34.5,'L')
room(6,'bedroom',4.0,33.0,8.0,37.9); room(6,'bedroom',8.0,33.0,13.5,37.9)
room(6,'corridor',4.0,31.74,13.5,33.0)
room(6,'kitchen',7.0,30.07,9.5,31.74); room(6,'bathroom',9.5,30.07,13.5,31.74)
# u3 (71) bottom-mid x12.6-20.5
room(3,'bedroom',12.6,0.0,16.06,5.66); room(3,'bedroom',16.06,0.0,19.0,5.66)
room(3,'living',19.0,0.0,21.0,5.86,'L'); room(3,'living',19.0,5.86,20.5,9.5,'L')
room(3,'kitchen',12.6,5.66,14.94,7.88); room(3,'corridor',14.94,5.66,16.56,9.5,'h')
room(3,'bathroom',16.56,5.66,19.0,7.88); room(3,'corridor',12.6,7.88,14.94,9.5,'h')
room(3,'corridor',16.56,7.88,19.0,9.5,'h')
# u1 (70) left-wrap x20.5-30.6
room(1,'bedroom',21.0,0.0,24.5,5.86); room(1,'bedroom',20.5,5.86,24.5,9.5)
room(1,'living',24.5,0.0,28.5,6.6); room(1,'bathroom',24.5,7.6,28.5,9.5)
room(1,'corridor',24.5,6.6,28.5,7.6,'h')
room(1,'kitchen',28.5,0.0,30.6,4.84)
# u5 (76) right column 4.5R
room(5,'bedroom',32.0,3.45,39.5,6.0); room(5,'bedroom',33.06,6.0,39.5,8.5)
room(5,'bedroom',27.9,11.3,33.06,15.5)
room(5,'living',33.06,8.5,39.5,15.5)
room(5,'kitchen',30.6,6.0,33.06,8.0); room(5,'bathroom',30.6,8.0,33.06,10.0)
room(5,'bathroom',30.6,3.45,32.0,6.0); room(5,'corridor',30.6,10.0,33.06,11.3)
# public
room(None,'corridor',2.0,11.0,12.2,12.2); room(None,'corridor',11.2,2.0,12.6,9.5)

groups=defaultdict(list)
for i,(u,t,g,gr) in enumerate(R):
    gg=g.intersection(FREE); key=(u,gr) if gr is not None else ('solo',i)
    groups[key].append((t,gg))
rooms=[]
for key,items in groups.items():
    t=items[0][0]; u=key[0] if key[0]!='solo' else R[key[1]][0]
    polys=[g for _,g in items if not g.is_empty]
    if not polys: continue
    merged=unary_union(polys)
    for p in getattr(merged,'geoms',[merged]):
        if p.geom_type=='Polygon' and p.area>0.5: rooms.append([u,t,p])
def seg_key(a,b):
    a=tuple(round(v,3) for v in a); b=tuple(round(v,3) for v in b); return tuple(sorted([a,b]))
segs={}; FACLINE=affinity.rotate(OUT,-TH,origin=CEN).boundary
for u,t,p in rooms:
    cs=list(p.exterior.coords)
    for a,b in zip(cs[:-1],cs[1:]):
        if math.hypot(b[0]-a[0],b[1]-a[1])<0.05: continue
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        if FACLINE.distance(Point(mid))<0.02: continue
        if any(c.boundary.distance(Point(mid))<0.02 for c in CORES_D): continue
        segs.setdefault(seg_key(a,b),[a,b])
def side_unit(mid,n):
    q=Point(mid[0]+n[0]*0.06,mid[1]+n[1]*0.06)
    for u,t,p in rooms:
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
for u,t,p in rooms:
    er=p.buffer(-0.18)
    src=er if (not er.is_empty and er.area>0.05) else p
    rp=src.representative_point(); labels.append((rot((rp.x,rp.y)),t,u))
doors=[]
def find(u,t,n=0):
    c=0
    for uu,tt,p in rooms:
        if uu==u and tt==t:
            if c==n: return p
            c+=1
    return None
def shared_door(pa,pb,w,k):
    if pa is None or pb is None: return
    inter=pa.boundary.intersection(pb.boundary)
    lines=[]
    for g in getattr(inter,'geoms',[inter]):
        if g.geom_type=='LineString' and g.length>0.3: lines.append(g)
        elif g.geom_type=='MultiLineString':
            lines+=[x for x in g.geoms if x.length>0.3]
    if not lines: return
    ln=max(lines,key=lambda g:g.length)
    m=ln.interpolate(0.5,normalized=True)
    doors.append((rot((m.x,m.y)),w,k))
def core_door(u,t,core_idx,w,k,n=0):
    p=find(u,t,n)
    if p is None: return
    cb=CORES_D[core_idx].boundary
    inter=p.boundary.intersection(cb.buffer(0.06))
    lines=[]
    for g in getattr(inter,'geoms',[inter]):
        if g.geom_type=='LineString' and g.length>0.5: lines.append(g)
    if not lines:
        # fallback: nearest point on core boundary to room
        return
    ln=max(lines,key=lambda g:g.length)
    m=ln.interpolate(0.5,normalized=True)
    rp=rot((m.x,m.y))
    cbR=CORES[core_idx].boundary
    pr=cbR.interpolate(cbR.project(Point(rp)))
    doors.append(((pr.x,pr.y),w,k))
def SD(u1,t1,n1,u2,t2,n2,w=0.85,k='room'):
    shared_door(find(u1,t1,n1),find(u2,t2,n2),w,k)
# u0
SD(0,'corridor',0,None,'corridor',0,1.0,'entrance')
SD(0,'bedroom',0,0,'corridor',0); SD(0,'bedroom',1,0,'living',0)
SD(0,'kitchen',0,0,'corridor',0); SD(0,'bathroom',0,0,'corridor',0)
SD(0,'living',0,0,'corridor',0)
# u2 bend
SD(2,'corridor',0,None,'corridor',1,1.0,'entrance')
SD(2,'bedroom',0,2,'corridor',0); SD(2,'bedroom',1,2,'corridor',0)
SD(2,'kitchen',0,2,'corridor',0); SD(2,'bathroom',0,2,'corridor',0)
SD(2,'living',0,2,'corridor',0)
# u4 left-up
core_door(4,'corridor',1,1.0,'entrance')
SD(4,'living',0,4,'corridor',0); SD(4,'bedroom',0,4,'living',0)
SD(4,'bedroom',1,4,'corridor',0); SD(4,'kitchen',0,4,'corridor',0)
SD(4,'bathroom',0,4,'corridor',0); SD(4,'storeroom',0,4,'corridor',0)
SD(4,'kitchen',0,4,'balcony',0,0.9)
# u6 top-left
core_door(6,'living',1,1.0,'entrance')
SD(6,'living',0,6,'corridor',0); SD(6,'bedroom',0,6,'corridor',0)
SD(6,'bedroom',1,6,'corridor',0); SD(6,'kitchen',0,6,'corridor',0)
SD(6,'bathroom',0,6,'corridor',0)
# u3 bottom-mid
SD(3,'corridor',0,None,'corridor',1,1.0,'entrance')
SD(3,'bedroom',0,3,'corridor',0); SD(3,'bedroom',1,3,'living',0)
SD(3,'kitchen',0,3,'corridor',0); SD(3,'bathroom',0,3,'corridor',0)
SD(3,'living',0,3,'corridor',0)
# u1 left-wrap
core_door(1,'corridor',2,1.0,'entrance')
SD(1,'bedroom',0,1,'living',0); SD(1,'bedroom',1,1,'corridor',0)
SD(1,'living',0,1,'corridor',0); SD(1,'bathroom',0,1,'corridor',0)
SD(1,'kitchen',0,1,'living',0)
# u5 right column
core_door(5,'corridor',2,1.0,'entrance')
SD(5,'bedroom',0,5,'bathroom',1); SD(5,'bathroom',1,5,'kitchen',0)
SD(5,'kitchen',0,5,'bathroom',0); SD(5,'bathroom',0,5,'corridor',0)
SD(5,'bedroom',1,5,'living',0); SD(5,'living',0,5,'corridor',0)
SD(5,'bedroom',2,5,'corridor',0)
def r2(p): return [round(p[0],2),round(p[1],2)]
layout={"facade":FAC,
 "walls":[{"path":[r2(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[({"at":r2(p),"type":t} if u is None else {"at":r2(p),"type":t,"unit":u}) for p,t,u in labels],
 "doors":[{"at":r2(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(layout,open('/home/agent/work/layout.json','w'))
print('rooms',len(rooms),'walls',len(walls),'labels',len(labels),'doors',len(doors))
