import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from conv import OUT, CORES, to_orig

F=0.38; CW=1.3; DEM=0.20; INT=0.10; COREW=0.20
inner=OUT.buffer(-F)
usable=inner.difference(unary_union(CORES))

corrA=box(3.5,11.74-CW,20.3,11.74)
corrB=box(20.3,11.47-CW,27.43,11.47)
corrMid=box(14.95,11.74,20.3,15.38)
corridor=unary_union([corrA,corrB,corrMid]).intersection(usable)

regions={
 4: box(3.5,0,13.39,11.74-CW),
 1: box(13.39,0,20.3,11.74-CW),
 2: unary_union([box(0,11.74,17.2,24),box(0,11.74-CW,3.5,11.74)]),
 3: box(20.3,0,27.7,11.47-CW),
 0: box(27.7,0,35,15.2),
}
regions={u:r.intersection(usable).difference(corridor) for u,r in regions.items()}

# room boxes per unit (will be clipped to region); leftover filled
roomboxes={
 4:[('bedroom',3.5,1.2,8.2,5.0),('living',3.5,5.0,8.2,10.44),('bedroom',8.2,1.2,13.39,5.6),
    ('corridor',8.2,5.6,11.0,10.44),('bathroom',11.0,5.6,13.39,7.0),('kitchen',11.0,7.0,13.39,10.44)],
 1:[('bedroom',13.39,1.05,17.2,5.0),('living',13.39,5.0,17.2,10.44),('storeroom',17.2,1.05,20.3,3.0),
    ('bathroom',17.2,3.0,20.3,5.0),('corridor',17.2,5.0,20.3,7.0),('kitchen',17.2,7.0,20.3,10.44)],
 2:[('corridor',3.5,11.74,7.37,14.0),('bedroom',3.5,14.0,7.37,17.0),('bedroom',3.5,17.0,7.37,20.0),
    ('living',3.5,20.0,13.39,23.0),('kitchen',7.37,18.44,11.0,20.5),('bathroom',11.0,18.44,13.39,20.5),
    ('bathroom',13.39,11.74,14.95,18.44),('corridor',13.39,18.44,14.95,22.0),('balcony',0.0,10.88,3.5,20.0)],
 3:[('bedroom',20.3,0.1,24.9,3.5),('living',20.3,3.5,24.9,10.17),('kitchen',24.9,0.1,26.1,3.5),
    ('bathroom',26.1,0.1,27.7,3.5),('living',24.9,3.5,27.7,5.47)],
 0:[('bedroom',27.7,0.1,29.78,4.4),('corridor',27.7,4.4,29.78,5.47),('bedroom',29.78,0.1,34.5,3.3),
    ('living',29.78,3.3,34.5,11.47),('kitchen',29.78,11.47,32.0,14.9),('bathroom',32.0,11.47,34.5,14.9)],
}
rooms=[]
for u,reg in regions.items():
    pieces=[]
    for t,x0,y0,x1,y1 in roomboxes[u]:
        g=box(x0,y0,x1,y1).intersection(reg)
        if g.area>0.05: pieces.append((t,g))
    covered=unary_union([g for t,g in pieces])
    leftover=reg.difference(covered)
    ls=[g for g in (leftover.geoms if hasattr(leftover,'geoms') else [leftover]) if g.area>0.05]
    for g in ls:
        # assign leftover to nearest room type by centroid distance
        rp=g.representative_point();best=None;bd=1e9
        for t,gg in pieces:
            dd=gg.distance(rp)
            if dd<bd:bd=dd;best=t
        pieces.append((best if best else 'corridor',g))
    for t,g in pieces:
        gs=g.geoms if hasattr(g,'geoms') else [g]
        for gg in gs:
            if gg.area>0.05: rooms.append((u,t,gg))

OPEN={(1,'living','kitchen'),(3,'living','kitchen'),(2,'living','kitchen')}
spaces=[(u,t,p) for u,t,p in rooms]+[(-1,'corridor',corridor)]
core_spaces=[(-2,'core',c) for c in CORES]
allsp=spaces+core_spaces
def owner(pt):
    for u,t,p in allsp:
        if p.covers(pt): return (u,t)
    if OUT.covers(pt): return (-3,'facade')
    return (-4,'outside')
edges={}
for u,t,p in allsp:
    for ring in [p.exterior]+list(p.interiors):
        cs=list(ring.coords)
        for i in range(len(cs)-1):
            a,b=cs[i],cs[i+1]
            if math.hypot(a[0]-b[0],a[1]-b[1])<1e-6: continue
            key=tuple(sorted([tuple(round(v,4) for v in a),tuple(round(v,4) for v in b)]))
            mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
            dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy);nx,ny=-dy/L,dx/L
            o1=owner(Point(mx+nx*0.02,my+ny*0.02));o2=owner(Point(mx-nx*0.02,my-ny*0.02))
            edges[key]=(a,b,o1,o2)
def thick(o1,o2):
    u1,t1=o1;u2,t2=o2
    if u1 in(-3,-4) or u2 in(-3,-4): return None
    if -2 in(u1,u2): return COREW
    if u1==u2:
        if (u1,t1,t2) in OPEN or (u1,t2,t1) in OPEN: return 0.0
        return INT
    return DEM
walls=[]
for key,(a,b,o1,o2) in edges.items():
    th=thick(o1,o2)
    if th is None: continue
    walls.append({'path':[[round(a[0],3),round(a[1],3)],[round(b[0],3),round(b[1],3)]],'thickness':th})
for c in CORES:
    walls.append({'path':[[round(x,3),round(y,3)] for x,y in c.exterior.coords],'thickness':COREW})

doors=[
 (9.6,10.44,1.0,'entrance'),(15.3,10.44,1.0,'entrance'),(5.4,11.74,1.0,'entrance'),
 (23.7,10.17,1.0,'entrance'),(28.6,5.47,1.0,'entrance'),
 (9.7,11.74,1.0,'room'),(27.0,11.47,1.0,'room'),
 (8.2,8.0,0.8,'room'),(5.8,5.0,0.8,'room'),(10.8,5.6,0.8,'room'),(11.0,8.5,0.8,'room'),(11.0,6.3,0.8,'room'),
 (15.3,5.0,0.8,'room'),(17.2,6.0,0.8,'room'),(18.7,5.0,0.8,'room'),(18.7,3.0,0.8,'room'),
 (5.4,14.0,0.8,'room'),(5.4,17.0,0.8,'room'),(5.4,20.0,0.8,'room'),(13.39,20.0,0.8,'room'),(13.39,15.0,0.8,'room'),
 (22.6,3.5,0.8,'room'),(27.0,3.5,0.8,'room'),
 (28.6,4.4,0.8,'room'),(29.78,4.9,0.8,'room'),(32.0,3.3,0.8,'room'),(30.9,11.47,0.8,'room'),(33.2,11.47,0.8,'room'),
]
doors=[{'at':[x,y],'width':w,'kind':k} for x,y,w,k in doors]
labels=[]
for u,t,p in rooms:
    labels.append({'at':list(p.representative_point().coords[0]),'type':t,'unit':u})
labels.append({'at':list(corrA.representative_point().coords[0]),'type':'corridor'})
labels.append({'at':list(corrB.representative_point().coords[0]),'type':'corridor'})
labels.append({'at':list(corrMid.representative_point().coords[0]),'type':'corridor'})

# measure
def wr(w):
    if w['thickness']<=0: return None
    return LineString(w['path']).buffer(w['thickness']/2.0,cap_style=2,join_style=2)
wu=unary_union([r for r in (wr(w) for w in walls) if r])
free=inner.difference(unary_union(CORES)).difference(wu)
regs=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
net={};unassigned=0
for g in regs:
    rp=g.representative_point();best=None
    for u,t,p in rooms:
        if p.covers(rp):best=(u,t);break
    if best is None:
        if corridor.covers(rp):best=(-1,'corridor')
    if best is None: unassigned+=g.area;continue
    u,t=best
    if u>=0 and t!='balcony': net[u]=net.get(u,0)+g.area
targets={0:72,1:61,2:91,3:63,4:72}
print('NET:',{k:round(v,1) for k,v in sorted(net.items())})
for u in range(5):
    n=net.get(u,0);print('unit',u,'%.1f'%n,'dev %+.1f%%'%(100*(n-targets[u])/targets[u]))
band=OUT.difference(inner)
covered=unary_union([free,wu,unary_union(CORES),band])
print('tiling %.3f unused %.1f unassigned %.1f nregs %d'%(covered.area/OUT.area,OUT.area-covered.area,unassigned,len(regs)))
print('corr %.1f'%corridor.area)
def clean(path):
    pts=to_orig(path)
    closed = len(pts)>2 and pts[0]==pts[-1]
    out=[]
    for p in pts:
        if not out or out[-1]!=p: out.append(p)
    if closed and out[0]!=out[-1]: out.append(out[0])
    return out
walls=[w for w in walls if len(set(map(tuple,clean(w['path']))))>=2]
out={'facade':F,
 'walls':[{'path':clean(w['path']),'thickness':w['thickness']} for w in walls],
 'labels':[{'at':to_orig([l['at']])[0],'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in labels],
 'doors':[{'at':to_orig([d['at']])[0],'width':d['width'],'kind':d['kind']} for d in doors]}
json.dump(out,open('layout.json','w'))
print('wrote',len(walls),'walls',len(labels),'labels',len(doors),'doors')
