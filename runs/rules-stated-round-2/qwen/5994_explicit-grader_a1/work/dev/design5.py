import sys, math, json
sys.path.insert(0, '/home/agent/work/dev')
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union, transform as sh_transform
from geom import outline, cores, DATA
FAC=0.3
def rot(deg):
    a=math.radians(deg)
    return lambda x,y,z=None:(x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))
L2W=rot(26.4); U2W=rot(21.3)
cores_u=unary_union(cores)
interior=outline.buffer(-FAC).difference(cores_u)
P1=(7.82,18.29); P2=(28.0,27.36)
dx,dy=P2[0]-P1[0],P2[1]-P1[1]; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
nx,ny=-uy,ux
def wing_hp(sign):
    far=200; A=(P1[0]-ux*80,P1[1]-uy*80); B=(P1[0]+ux*80,P1[1]+uy*80)
    return Polygon([A,B,(B[0]+nx*far*sign,B[1]+ny*far*sign),(A[0]+nx*far*sign,A[1]+ny*far*sign)])
LOW=wing_hp(-1); UP=wing_hp(1)
# explicit rooms: (unit,type,frame,rect)
ROOMS=[]
def r(u,t,fr,x0,y0,x1,y1): ROOMS.append((u,t,fr,(x0,y0,x1,y1)))
# U1 5.5
r(1,'bedroom','L',15.77,3.0,20.0,6.8)
r(1,'bedroom','L',15.77,-0.8,20.0,3.0)
r(1,'bedroom','L',15.77,-4.4,20.0,-0.8)
r(1,'bedroom','L',15.77,-7.83,20.0,-4.4)
r(1,'living','L',20.0,-7.83,24.8,2.5)
r(1,'kitchen','L',24.8,-7.83,28.17,-1.0)
r(1,'bathroom','L',24.8,-1.0,26.9,1.5)
r(1,'bathroom','L',24.8,1.5,26.9,4.0)
r(1,'corridor','L',20.0,2.5,24.8,6.8)
r(1,'corridor','L',24.8,4.0,26.9,6.8)
# U2 2.5  (bbox x28.17-39.55 y-7.83-3.24); bulge -> balcony
r(2,'living','L',28.17,-7.83,32.0,-2.0)
r(2,'bedroom','L',32.0,-7.83,36.3,-2.0)
r(2,'balcony','L',36.3,-7.83,39.55,-2.0)
r(2,'kitchen','L',28.17,-2.0,31.5,1.71)
r(2,'bathroom','L',31.5,-2.0,34.0,1.71)
r(2,'corridor','L',34.0,-2.0,39.55,1.71)
r(2,'storeroom','L',31.68,1.71,38.0,3.24)
# U0 3.5 (top strip y7.5-12.88 full width + living left ext y6.8-7.5)
r(0,'bedroom','L',15.77,10.0,20.0,12.88)
r(0,'living','L',15.77,6.8,20.0,10.0)
r(0,'kitchen','L',20.0,6.8,24.0,10.0)
r(0,'bathroom','L',24.0,6.8,29.0,10.0)
r(0,'corridor','L',20.0,10.0,31.5,12.88)
r(0,'corridor','L',29.0,7.5,31.5,10.0)
r(0,'bedroom','L',31.5,7.5,36.3,12.88)
# U5 4.5 (x13.8-25.35 y23-35.39)
r(5,'bedroom','U',13.8,31.5,17.3,35.39)
r(5,'bedroom','U',13.8,27.8,17.3,31.5)
r(5,'bedroom','U',13.8,23.0,17.3,27.8)
r(5,'living','U',17.3,28.5,25.35,35.39)
r(5,'kitchen','U',17.3,23.0,21.0,25.5)
r(5,'corridor','U',17.3,25.5,25.35,28.5)
r(5,'bathroom','U',21.0,23.0,23.0,25.5)
r(5,'bathroom','U',23.0,23.0,24.1,25.5)
# U3 2.5 (x25.35-35.5 y25.96-35.39 + right strip)
r(3,'living','U',25.35,29.5,30.5,35.39)
r(3,'bedroom','U',30.5,29.5,35.5,35.39)
r(3,'kitchen','U',25.35,25.96,29.0,29.5)
r(3,'bathroom','U',29.0,25.96,31.5,29.5)
r(3,'corridor','U',31.5,25.96,35.5,29.5)
r(3,'corridor','U',34.34,21.55,35.5,29.5)
r(3,'storeroom','U',34.34,18.7,35.5,21.55)
# U4 3.5 (left x13.8-24.1 y14-23 + right x25.35-35.5 y14-18.7)
r(4,'bedroom','U',13.8,18.5,17.3,23.0)
r(4,'bedroom','U',13.8,14.0,17.3,18.5)
r(4,'living','U',17.3,14.0,24.1,19.0)
r(4,'corridor','U',17.3,19.0,24.1,20.5)
r(4,'kitchen','U',17.3,20.5,21.0,23.0)
r(4,'bathroom','U',21.0,20.5,24.1,23.0)
r(4,'corridor','U',24.1,14.0,25.35,19.5)
r(4,'corridor','U',25.35,14.0,30.0,18.7)
r(4,'storeroom','U',30.0,14.0,31.5,18.7)
# public corridor rects
CORR=[('L',26.9,-1,28.17,7.5),('L',28.17,6.11,36.3,7.5),('L',28.17,1.71,30.14,6.11),
      ('U',24.1,19.5,25.35,25.5),('U',25.35,23.75,27.35,25),('U',25.35,18.7,35.5,21.55),
      ('U',32.5,14.0,35.5,18.7)]
# clip rooms
clean=[]
for (u,t,fr,rect) in ROOMS:
    tw=L2W if fr=='L' else U2W; hp=LOW if fr=='L' else UP
    rp=sh_transform(tw,box(*rect)).intersection(interior).intersection(hp)
    for g in (rp.geoms if hasattr(rp,'geoms') else [rp]):
        if g.area>0.4: clean.append((u,t,g))
corrpolys=[]
for (fr,x0,y0,x1,y1) in CORR:
    tw=L2W if fr=='L' else U2W; hp=LOW if fr=='L' else UP
    cp=sh_transform(tw,box(x0,y0,x1,y1)).intersection(interior).intersection(hp)
    for g in (cp.geoms if hasattr(cp,'geoms') else [cp]):
        if g.area>0.3: corrpolys.append(g)
# merge pieces: living/corridor/kitchen/storeroom by type; bedroom/bathroom kept separate
from collections import defaultdict
mg=defaultdict(list)
ctr=defaultdict(int)
for (u,t,g) in clean:
    if t in ('bedroom','bathroom'):
        ctr[(u,t)]+=1; key=(u,t,ctr[(u,t)])
    else:
        key=(u,t)
    mg[key].append(g)
rooms=[]  # (u,t,poly)
for key,gs in mg.items():
    u,t=key[0],key[1]
    m=unary_union(gs)
    for g in (m.geoms if hasattr(m,'geoms') else [m]):
        if g.area>0.4: rooms.append((u,t,g))
corrU=unary_union(corrpolys)
corrs=[g for g in (corrU.geoms if hasattr(corrU,'geoms') else [corrU]) if g.area>0.3]
inner=outline.buffer(-FAC)
# walls: node all boundaries, classify each sub-segment by bordering rooms
blines=[g.boundary for (u,t,g) in rooms]+[g.boundary for g in corrs]+[c.boundary for c in cores]
bendln=LineString([(P1[0]-ux*40,P1[1]-uy*40),(P1[0]+ux*40,P1[1]+uy*40)]).intersection(outline)
blines.append(bendln)
noded=unary_union(blines)
segs=[]
for ln in (noded.geoms if hasattr(noded,'geoms') else [noded]):
    cs=list(ln.coords)
    for a,b in zip(cs,cs[1:]): segs.append((a,b))
def skip(a,b):
    m=Point(((a[0]+b[0])/2,(a[1]+b[1])/2))
    return outline.boundary.distance(m)<0.06 or inner.boundary.distance(m)<0.06
seen=set(); walls=[]
def border_types(a,b):
    mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
    dx,dy=b[0]-a[0],b[1]-a[1]; Ln=math.hypot(dx,dy) or 1
    nx,ny=-dy/Ln,dx/Ln
    ts=set(); us=set()
    for s in (0.12,-0.12):
        p=Point(mx+nx*s,my+ny*s)
        for (u,t,g) in rooms:
            if g.contains(p): ts.add(t); us.add(u)
    return ts,us
for a,b in segs:
    ka=(round(a[0],2),round(a[1],2)); kb=(round(b[0],2),round(b[1],2))
    key=tuple(sorted((ka,kb)))
    if key in seen: continue
    seen.add(key)
    if skip(a,b): continue
    if math.hypot(b[0]-a[0],b[1]-a[1])<0.05: continue
    ts,us=border_types(a,b)
    th=0.15
    if ts=={'living','kitchen'} and len(us)==1: th=0.0
    walls.append({'path':[list(ka),list(kb)],'thickness':th})
# labels (eroded-safe interior point)
labels=[]
def safepoint(g):
    e=g.buffer(-0.25)
    if e.is_empty or e.area<0.1: e=g.buffer(-0.1)
    if e.is_empty: e=g
    return e.representative_point()
for (u,t,g) in rooms:
    p=safepoint(g); labels.append({'at':[round(p.x,2),round(p.y,2)],'type':t,'unit':u})
for g in corrs:
    p=safepoint(g); labels.append({'at':[round(p.x,2),round(p.y,2)],'type':'corridor'})
# doors
allf=[(g,t,u) for (u,t,g) in rooms]+[(g,'corridor',None) for g in corrs]
def shared(f1,f2):
    b=f1.boundary.intersection(f2.buffer(0.03))
    if b.is_empty or b.length<0.6: return None
    seg=max(b.geoms,key=lambda g:g.length) if hasattr(b,'geoms') else b
    if seg.length<0.6: return None
    p=seg.interpolate(0.5,normalized=True); return (p.x,p.y),seg.length
doors=[]
staircores=[cores[0],cores[2]]
PUBLIC={'corridor','living','kitchen'}
for u in set(x[0] for x in rooms):
    best=None;bl=0
    for (f,t,uu) in allf:
        if uu!=u or t not in PUBLIC: continue
        for cf in corrs:
            se=shared(f,cf)
            if se and se[1]>bl: bl=se[1];best=se[0]
    if best is None:
        for (f,t,uu) in allf:
            if uu!=u or t not in PUBLIC: continue
            for sc in staircores:
                se=shared(f,sc)
                if se and se[1]>bl: bl=se[1];best=se[0]
    if best: doors.append({'at':[round(best[0],2),round(best[1],2)],'width':1.0,'kind':'entrance'})
    else: print('NO ENTRANCE unit',u)
FORBID={frozenset({'kitchen','bathroom'})}
for u in set(x[0] for x in rooms):
    uf=[(f,t) for (f,t,uu) in allf if uu==u]
    for i,(f1,t1) in enumerate(uf):
        for (f2,t2) in uf[i+1:]:
            if t1==t2: continue
            if frozenset({t1,t2}) in FORBID: continue
            se=shared(f1,f2)
            if se and se[1]>=0.8:
                w=1.4 if {t1,t2}=={'living','kitchen'} else 0.85
                doors.append({'at':[round(se[0][0],2),round(se[0][1],2)],'width':w,'kind':'room'})
out={'facade':FAC,'walls':walls,'labels':labels,'doors':doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('walls',len(walls),'labels',len(labels),'doors',len(doors),'entrances',sum(d['kind']=='entrance' for d in doors))
import pickle
pickle.dump((rooms,corrs),open('/home/agent/work/dev/clean.pkl','wb'))
