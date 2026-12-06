import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from conv import OUT, CORES, to_orig

F=0.45; CW=1.3; DEM=0.20; INT=0.12; COREW=0.20
rooms=[]
def B(u,t,x0,y0,x1,y1): rooms.append((u,t,box(x0,y0,x1,y1)))
def P(u,t,coords): rooms.append((u,t,Polygon(coords)))

corrA=box(3.5,11.74-CW,20.3,11.74)
corrB=box(20.3,11.47-CW,27.43,11.47)
corrMid=box(14.95,11.74,20.3,15.38)
corridors=[corrA,corrB,corrMid]

# UNIT 4 left-below
B(4,'bedroom',3.5,1.2,8.2,5.0)
B(4,'living',3.5,5.0,8.2,10.44)
B(4,'bedroom',8.2,1.2,13.39,5.6)
B(4,'corridor',8.2,5.6,11.0,10.44)
B(4,'bathroom',11.0,5.6,13.39,7.0)
B(4,'kitchen',11.0,7.0,13.39,10.44)
# UNIT 1 middle-below
B(1,'bedroom',13.39,1.05,17.2,5.0)
B(1,'living',13.39,5.0,17.2,10.44)
B(1,'storeroom',17.2,1.05,20.3,3.0)
B(1,'bathroom',17.2,3.0,20.3,5.0)
B(1,'corridor',17.2,5.0,20.3,7.0)
B(1,'kitchen',17.2,7.0,20.3,10.44)
# UNIT 2 left-above
B(2,'corridor',3.5,11.74,7.37,14.0)
B(2,'bedroom',3.5,14.0,7.37,17.0)
B(2,'bedroom',3.5,17.0,7.37,20.0)
P(2,'living',[(3.5,20.0),(7.37,20.0),(7.37,18.44),(13.39,18.44),(13.39,23.0),(3.5,23.0)])
B(2,'kitchen',7.37,18.44,11.0,20.5)
B(2,'bathroom',11.0,18.44,13.39,20.5)
B(2,'bathroom',13.39,11.74,14.95,18.44)
B(2,'corridor',13.39,18.44,14.95,22.0)
B(2,'balcony',0.0,10.88,3.5,20.0)
# UNIT 3 right-left
B(3,'bedroom',20.3,0.1,24.9,3.5)
P(3,'living',[(20.3,3.5),(27.43,3.5),(27.43,5.47),(24.9,5.47),(24.9,10.17),(20.3,10.17)])
B(3,'kitchen',24.9,0.1,26.1,3.5)
B(3,'bathroom',26.1,0.1,27.43,3.5)
# UNIT 0 right-right
B(0,'bedroom',27.43,0.1,29.78,4.4)
B(0,'corridor',27.43,4.4,29.78,5.47)
B(0,'bedroom',29.78,0.1,34.5,3.3)
B(0,'living',29.78,3.3,34.5,11.47)
B(0,'kitchen',29.78,11.47,32.0,14.9)
B(0,'bathroom',32.0,11.47,34.5,14.9)

# open-plan pairs (zero thickness): (unit, typeA, typeB)
OPEN={(1,'living','kitchen'),(3,'living','kitchen'),(2,'living','kitchen')}

spaces=[(u,t,p) for u,t,p in rooms]+[(-1,'corridor',c) for c in corridors]
core_spaces=[(-2,'core',c) for c in CORES]
allsp=spaces+core_spaces
def owner(pt):
    for u,t,p in allsp:
        if p.covers(pt): return (u,t)
    if OUT.covers(pt): return (-3,'facade')
    return (-4,'outside')
edges={}
for u,t,p in allsp:
    cs=list(p.exterior.coords)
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
# core ring walls
for c in CORES:
    cs=list(c.exterior.coords)
    walls.append({'path':[[round(x,3),round(y,3)] for x,y in cs],'thickness':COREW})

# doors (rotated frame): (x,y,width,kind)
doors=[
 (9.6,10.44,1.0,'entrance'),   # unit4 hall
 (15.3,10.44,1.0,'entrance'),  # unit1 living
 (5.4,11.74,1.0,'entrance'),   # unit2 hall
 (23.7,10.17,1.0,'entrance'),  # unit3 living
 (28.6,5.47,1.0,'entrance'),   # unit0 hall onto stairB
 (9.7,11.74,1.0,'room'),       # corridorA -> stairA
 (27.0,11.47,1.0,'room'),      # corridorB -> stairB
 # unit4 room doors
 (8.2,8.0,0.8,'room'),(5.8,5.0,0.8,'room'),(10.8,5.6,0.8,'room'),(11.0,8.5,0.8,'room'),(11.0,6.3,0.8,'room'),
 # unit1
 (15.3,5.0,0.8,'room'),(17.2,8.5,0.0,'room'),(17.2,6.0,0.8,'room'),(18.7,5.0,0.8,'room'),(18.7,3.0,0.8,'room'),
 # unit2
 (5.4,14.0,0.8,'room'),(5.4,17.0,0.8,'room'),(5.4,20.0,0.8,'room'),(13.39,20.0,0.8,'room'),(13.39,15.0,0.8,'room'),
 # unit3
 (22.6,3.5,0.8,'room'),(26.7,3.5,0.8,'room'),
 # unit0
 (28.6,4.4,0.8,'room'),(29.78,4.9,0.8,'room'),(32.0,3.3,0.8,'room'),(30.9,11.47,0.8,'room'),(33.2,11.47,0.8,'room'),
]
doors=[{'at':[x,y],'width':w,'kind':k} for x,y,w,k in doors if w>0]

labels=[]
for u,t,p in rooms:
    labels.append({'at':list(p.representative_point().coords[0]),'type':t,'unit':u})
for c in corridors:
    labels.append({'at':list(c.representative_point().coords[0]),'type':'corridor'})

# ---- local converter ----
inner=OUT.buffer(-F)
def wr(w):
    if w['thickness']<=0: return None
    return LineString(w['path']).buffer(w['thickness']/2.0,cap_style=2,join_style=2)
wu=unary_union([r for r in (wr(w) for w in walls) if r])
# doors cut
dcut=[]
for d in doors:
    x,y=d['at'];w=d['width']
    # find wall direction near point
    best=None;bd=1e9
    for ww in walls:
        if ww['thickness']<=0: continue
        ls=LineString(ww['path']);dd=ls.distance(Point(x,y))
        if dd<bd: bd=dd;best=ww
    if best is None: continue
    p=best['path'];seg=None;sd=1e9
    for i in range(len(p)-1):
        ls=LineString([p[i],p[i+1]]);dd=ls.distance(Point(x,y))
        if dd<sd: sd=dd;seg=(p[i],p[i+1])
    dx=seg[1][0]-seg[0][0];dy=seg[1][1]-seg[0][1];L=math.hypot(dx,dy)
    if L<1e-9: continue
    ux,uy=dx/L,dy/L
    r=Polygon([(x-ux*w/2-uy*best['thickness']/2,y-uy*w/2+ux*best['thickness']/2),
               (x+ux*w/2-uy*best['thickness']/2,y+uy*w/2+ux*best['thickness']/2),
               (x+ux*w/2+uy*best['thickness']/2,y+uy*w/2-ux*best['thickness']/2),
               (x-ux*w/2+uy*best['thickness']/2,y-uy*w/2-ux*best['thickness']/2)])
    dcut.append(r)
eff=wu
free=inner.difference(unary_union(CORES)).difference(eff)
regs=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
net={};assigned=0;unassigned=0
for g in regs:
    rp=g.representative_point();best=None
    for u,t,p in rooms:
        if p.covers(rp):best=(u,t);break
    if best is None:
        for c in corridors:
            if c.covers(rp):best=(-1,'corridor');break
    if best is None: unassigned+=g.area;continue
    u,t=best;assigned+=g.area
    if u>=0 and t!='balcony': net[u]=net.get(u,0)+g.area
targets={0:72,1:61,2:91,3:63,4:72}
print('NET:',{k:round(v,1) for k,v in sorted(net.items())})
for u in range(5):
    n=net.get(u,0);print('unit',u,'%.1f'%n,'dev %+.1f%%'%(100*(n-targets[u])/targets[u]))
band=OUT.difference(inner)
covered=unary_union([free,eff,unary_union(CORES),band])
print('tiling %.3f unused %.1f'%(covered.area/OUT.area, OUT.area-covered.area))
print('corr %.1f'%unary_union(corridors).intersection(inner).area,'unassigned regions %.1f'%unassigned,'nregs',len(regs))

# write layout.json in original coords
out={'facade':F,
 'walls':[{'path':to_orig(w['path']),'thickness':w['thickness']} for w in walls],
 'labels':[{'at':to_orig([l['at']])[0],'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in labels],
 'doors':[{'at':to_orig([d['at']])[0],'width':d['width'],'kind':d['kind']} for d in doors]}
json.dump(out,open('layout.json','w'))
print('wrote layout.json',len(walls),'walls',len(labels),'labels',len(doors),'doors')
