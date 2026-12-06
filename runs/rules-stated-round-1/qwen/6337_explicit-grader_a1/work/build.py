import json, math
from shapely.geometry import Polygon, box, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize
from conv import OUT, CORES, to_orig, to_rot

F=0.45          # facade
CW=1.6          # corridor width
DEM=0.20        # demising wall
INT=0.12        # internal wall
COREW=0.20      # wall against core

# ---- spaces defined in rotated frame (centerline polygons) ----
rooms=[]  # (unit, type, polygon)
def R(unit,typ,poly): rooms.append((unit,typ,Polygon(poly)))
def B(unit,typ,x0,y0,x1,y1): rooms.append((unit,typ,box(x0,y0,x1,y1)))

corrA=box(3.5,11.74-CW,20.3,11.74)
corrB=box(20.3,11.47-CW,27.43,11.47)
corridors=[corrA,corrB]

# UNIT 4 left-below  (72)
B(4,'living',3.5,4.6,8.2,10.14)
B(4,'bedroom',3.5,1.2,8.2,4.6)
B(4,'bedroom',8.2,1.2,13.39,5.6)
B(4,'kitchen',8.2,5.6,13.39,8.0)
B(4,'bathroom',8.2,8.0,11.0,10.14)
B(4,'corridor',11.0,8.0,13.39,10.14)
# UNIT 1 middle-below (61)
B(1,'living',13.39,4.6,20.3,10.14)
B(1,'bedroom',13.39,1.05,17.2,4.6)
B(1,'kitchen',17.2,1.05,20.3,4.6)
B(1,'bathroom',17.2,4.6,20.3,6.4)
B(1,'corridor',13.39,4.6,17.2,6.4)  # placeholder overlap fix later
# UNIT 2 left-above (91)
B(2,'bedroom',3.5,15.4,7.37,23.0)
B(2,'living',7.37,18.44,13.39,23.0)
B(2,'bedroom',13.39,15.4,14.95,22.0)
B(2,'kitchen',3.5,11.74,7.37,15.4)
B(2,'bathroom',13.39,11.74,14.95,15.4)
B(2,'balcony',0.0,10.88,3.5,20.0)
# UNIT 3 right-left (63)
B(3,'living',20.3,4.6,24.9,9.87)
B(3,'bedroom',20.3,0.1,24.9,4.6)
B(3,'bedroom',24.9,0.1,27.43,5.47)
B(3,'kitchen',24.9,5.47,27.43,8.5)
B(3,'bathroom',24.9,8.5,27.43,9.87)
# UNIT 0 right-right (72)
B(0,'living',29.78,5.47,34.5,11.47)
B(0,'bedroom',29.78,0.1,34.5,5.47)
B(0,'bedroom',27.43,0.1,29.78,5.47)
B(0,'kitchen',29.78,11.47,34.5,14.9)
B(0,'bathroom',27.43,5.47,29.78,8.0)
B(0,'corridor',27.43,8.0,29.78,11.47)

labels=[]
for u,t,p in rooms:
    labels.append({'at':list(p.representative_point().coords[0]),'type':t,'unit':u})
for c in corridors:
    labels.append({'at':list(c.representative_point().coords[0]),'type':'corridor'})

# ---- extract walls from shared edges ----
spaces=[(u,t,p) for u,t,p in rooms]+[(-1,'corridor',c) for c in corridors]
core_spaces=[(-2,'core',c) for c in CORES]
allsp=spaces+core_spaces

def side_owner(pt):
    for u,t,p in allsp:
        if p.covers(pt): return (u,t)
    if OUT.covers(pt): return (-3,'facade')
    return (-4,'outside')

edges={}
for u,t,p in allsp:
    coords=list(p.exterior.coords)
    for i in range(len(coords)-1):
        a=coords[i]; b=coords[i+1]
        if abs(a[0]-b[0])<1e-9 and abs(a[1]-b[1])<1e-9: continue
        key=tuple(sorted([tuple(round(v,4) for v in a),tuple(round(v,4) for v in b)]))
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
        nx,ny=-dy/L,dx/L
        eps=0.02
        o1=side_owner(Point(mx+nx*eps,my+ny*eps))
        o2=side_owner(Point(mx-nx*eps,my-ny*eps))
        edges[key]=(a,b,o1,o2)

def wall_thick(o1,o2):
    u1,t1=o1; u2,t2=o2
    if -3 in (u1,u2) or -4 in (u1,u2): return None  # facade/outside
    if -2 in (u1,u2): return COREW   # core boundary
    if u1==u2:
        return INT
    return DEM

walls=[]
for key,(a,b,o1,o2) in edges.items():
    th=wall_thick(o1,o2)
    if th is None: continue
    walls.append({'path':[[round(a[0],3),round(a[1],3)],[round(b[0],3),round(b[1],3)]],'thickness':th,'o1':o1,'o2':o2})

# ---- local converter: measure net areas ----
inner=OUT.buffer(-F)
def wall_rect(w):
    if w['thickness']<=0: return None
    return LineString(w['path']).buffer(w['thickness']/2.0,cap_style=2,join_style=2)
wunion=unary_union([r for r in (wall_rect(w) for w in walls) if r])
free=inner.difference(unary_union(CORES)).difference(wunion)
regs=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
# assign each region to a label
net={}; counts={}
for g in regs:
    rp=g.representative_point()
    best=None
    for u,t,p in rooms:
        if p.covers(rp): best=(u,t);break
    if best is None:
        for c in corridors:
            if c.covers(rp): best=(-1,'corridor');break
    if best is None:
        continue
    u,t=best
    if u>=0 and t!='balcony':
        net[u]=net.get(u,0)+g.area
    counts[best]=counts.get(best,0)+1
print('NET areas:',{k:round(v,1) for k,v in sorted(net.items())})
targets={0:72,1:61,2:91,3:63,4:72}
for u in range(5):
    n=net.get(u,0); print('unit',u,'net %.1f'%n,'target',targets[u],'dev %+.1f%%'%(100*(n-targets[u])/targets[u]))
# tiling
covered=unary_union([inner.difference(free), wunion, unary_union(CORES)])
tiling=covered.area/OUT.area
print('tiling %.3f'%tiling, 'unused %.1f'%(OUT.area-covered.area))
print('corr area %.1f'%(unary_union(corridors).intersection(inner).area))
print('nregions',len(regs))
