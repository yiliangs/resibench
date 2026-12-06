from build import *
from shapely.geometry import Point, LineString
import json

walls=[]
def W(pts,th): walls.append((pts,th))
def V(x,th,y0=-3,y1=10): W([[x,y0],[x,y1]],th)
def H(y,x0,x1,th): W([[x0,y],[x1,y]],th)

Lx=12.6; Rx=21.7
V(16.06,0.2); V(18.60,0.2)
H(7.92,16.06,18.60,0.14); H(-0.76,16.06,18.60,0.14)
V(Lx,0.2); V(Rx,0.2)

# unit0
W([[7.5,3.4],[7.5,10]],0.12); V(10.3,0.12)
H(3.4,2,10.3,0.12); H(2.2,10.3,Lx,0.12); H(4.7,10.3,Lx,0.12)

# unit1
cy0,cy1=2.75,3.95
H(cy0,Rx,41,0.12); H(cy1,Rx,41,0.12)
for x in [24.6,28.6,32.6,35.2]: W([[x,cy1],[x,10]],0.12)
for x in [29.8,33.0,35.4,37.5]: W([[x,-3],[x,cy0]],0.12)

labels=[]
def L(x,y,t,u=None):
    d={'at':[x,y],'type':t}
    if u is not None: d['unit']=u
    labels.append(d)
L(14.3,3.3,'corridor'); L(20.1,3.3,'corridor')
L(6.5,1.2,'living',0); L(5.4,5.6,'bedroom',0); L(8.9,5.6,'kitchen',0)
L(11.4,6.2,'bathroom',0); L(11.4,3.4,'corridor',0); L(11.4,0.6,'storeroom',0)
L(23.0,4.7,'kitchen',1); L(26.6,6.0,'bedroom',1); L(30.6,6.0,'bedroom',1)
L(33.9,5.5,'bathroom',1); L(37.2,6.0,'bedroom',1)
L(25.7,0.9,'living',1); L(31.4,0.9,'bedroom',1); L(34.2,0.9,'bathroom',1)
L(36.4,0.9,'storeroom',1); L(38.4,0.9,'bathroom',1)
L(30.0,3.35,'corridor',1)

doors=[]
def D(x,y,w,k): doors.append({'at':[x,y],'width':w,'kind':k})
D(Lx,3.4,1.0,'entrance'); D(Rx,3.35,1.0,'entrance')
D(16.06,3.3,1.2,'room'); D(18.60,3.3,1.2,'room')
D(6.0,3.4,0.8,'room'); D(8.9,3.4,0.8,'room'); D(10.3,3.0,0.8,'room')
D(11.4,4.7,0.8,'room'); D(11.4,2.2,0.8,'room')
D(23.0,cy1,0.8,'room'); D(26.6,cy1,0.8,'room'); D(30.6,cy1,0.8,'room'); D(33.9,cy1,0.8,'room'); D(37.2,cy1,0.8,'room')
D(25.7,cy0,0.9,'room'); D(31.4,cy0,0.8,'room'); D(34.2,cy0,0.8,'room'); D(36.4,cy0,0.8,'room'); D(38.4,cy0,0.8,'room')

for c in data['cores']:
    if c['type']=='shaft':
        poly=tf(Polygon(c['polygon']))
        W([(round(x,3),round(y,3)) for x,y in poly.exterior.coords],0.1)

ww,ua,cov,unused,comps=build(walls,labels,doors)

# ---- validate labels clear of walls/facade/cores (in frame) ----
innerF=tf(OUTLINE.buffer(-0.3))
wallbuffers=[]
for path,th in walls:
    ln=LineString(path).intersection(innerF)
    for s in ([ln] if ln.geom_type=='LineString' else list(ln.geoms)):
        if s.geom_type=='LineString' and s.length>0.02:
            wallbuffers.append(s.buffer(max(th,0.02)/2.0,cap_style=2))
wb=unary_union(wallbuffers)
print('--- label clearance ---')
for l in labels:
    p=Point(l['at'])
    inwall=wb.contains(p) or wb.buffer(0.001).contains(p)
    incore=any(c.contains(p) for c in CORES_F)
    infacade=not innerF.contains(p)
    if inwall or incore or infacade: print('  BAD LABEL',l,'wall',inwall,'core',incore,'facade',infacade)
print('  (none above = all clear)')

# ---- connectivity: cut doors, check rooms reach entrance ----
# build spaces with doors cut
doorcuts=[]
for d in doors:
    p=Point(d['at'])
    # find wall direction: sample nearest wall segment
    best=None;bd=1e9
    for path,th in walls:
        ln=LineString(path)
        dd=ln.distance(p)
        if dd<bd: bd=dd;best=(ln,th)
    ln,th=best
    # project point onto line, get tangent
    t=ln.project(p); pt=ln.interpolate(t)
    eps=0.05
    p1=ln.interpolate(max(0,t-eps)); p2=ln.interpolate(min(ln.length,t+eps))
    import math
    dx=p2.x-p1.x; dy=p2.y-p1.y; norm=math.hypot(dx,dy)
    dx,dy=dx/norm,dy/norm
    hw=d['width']/2.0
    a=(pt.x-dx*hw,pt.y-dy*hw); b=(pt.x+dx*hw,pt.y+dy*hw)
    doorcuts.append(LineString([a,b]).buffer(th/2.0+0.02,cap_style=2))
barriers=unary_union([make_valid(w) for w in wallbuffers]+[make_valid(c) for c in CORES_F])
barriers=barriers.difference(unary_union(doorcuts))
sp=make_valid(innerF).difference(barriers)
scomps=[g for g in (sp.geoms if sp.geom_type!='Polygon' else [sp]) if g.geom_type=='Polygon' and g.area>0.05]
def cellof(p):
    for c in scomps:
        if c.buffer(0.02).contains(p): return c
    return None
# map labels to door-connected comps
print('--- connectivity ---')
# entrance cells
ent0=cellof(Point(Lx,3.4)); 
# find public corridor cells
pub=[c for c in scomps if any(l.get('unit') is None and c.buffer(0.02).contains(Point(l['at'])) for l in labels)]
for u in (0,1):
    entdoor=[d for d in doors if d['kind']=='entrance' and ((u==0 and abs(d['at'][0]-Lx)<0.01) or (u==1 and abs(d['at'][0]-Rx)<0.01))][0]
    entcell=cellof(Point(entdoor['at']))
    for l in labels:
        if l.get('unit')==u:
            c=cellof(Point(l['at']))
            ok = (c is not None and entcell is not None and c.equals(entcell))
            if not ok: print('  NOT CONNECTED unit',u,l['type'],l['at'])
print('  (none above = all rooms connected to entrance)')
# entrance connects to public corridor
for u,Lxx in ((0,Lx),(1,Rx)):
    entcell=cellof(Point(Lxx,3.4 if u==0 else 3.35))
    conn=any(entcell.equals(pc) for pc in pub) if entcell else False
    print('  entrance unit',u,'reaches public corridor:',conn)

print('areas',ua,'coverage',cov)
