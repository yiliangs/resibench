import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

INPUT = json.loads(open('input.json').read())
theta = math.radians(13.0)
u = (math.cos(theta), math.sin(theta)); v = (-math.sin(theta), math.cos(theta))
a0, b0 = 3.4, -0.78
O = (a0*u[0]+b0*v[0], a0*u[1]+b0*v[1])
def L2G(p): return (O[0]+p[0]*u[0]+p[1]*v[0], O[1]+p[0]*u[1]+p[1]*v[1])
def G2L(p):
    dx,dy=p[0]-O[0],p[1]-O[1]; return (dx*u[0]+dy*u[1], dx*v[0]+dy*v[1])
ol = Polygon([G2L(p) for p in INPUT['outline']])
def core_local(c):
    pg=c['polygon']
    if isinstance(pg,dict):
        return Polygon([G2L(p) for p in pg['exterior']],[[G2L(p) for p in h] for h in pg['holes']])
    return Polygon([G2L(p) for p in pg])
cores=[core_local(c) for c in INPUT['cores']]
core_union=unary_union(cores)
FACADE=0.3
interior=ol.buffer(-FACADE)

W=[]; LB=[]; DR=[]
def wall(path,t): W.append((path,t))
def lab(p,t,unit=None): LB.append((p,t,unit))
def door(p,w,k): DR.append((p,w,k))

X0=4.6; X2=13.5; XM=9.0
CS=6.84; CE=10.50; CB=6.47; CT=10.17
YB=5.07; YBAL=13.6
T=0.12; TD=0.2

# ---- corridor (L: south band + west flank) ----
wall([(X0,YB),(X2,YB)],TD)            # unit1 top / corridor south band bottom
wall([(CS,CB),(CS,CT)],TD)            # core west face (corridor flank east)
wall([(CS,CB),(CE,CB)],TD)            # core south face (stair door)
wall([(CE,CB),(X2,CB)],TD)            # east flank bottom -> separates east flank(unit2) from corridor
wall([(X0,CT),(X2,CT)],TD)            # core north face / north-middle bottom
wall([(CE,CT),(CE,CB)],TD)            # core east face (unit2 east flank west side)
wall([(X0,0.0),(X0,CT)],TD)           # demising unit0 | middle
wall([(X2,0.0),(X2,CB)],TD)           # demising unit2 | middle (flank above CB merges)
wall([(XM,CT),(XM,15.6)],TD)          # north-middle split unit0|unit2
wall([(0.0,YBAL),(17.5,YBAL)],T)      # balcony band bottom across north

# ---- unit0 ----
wall([(0.0,6.6),(X0,6.6)],T)          # living top
wall([(0.0,8.6),(2.4,8.6)],T)         # kitchen | bath
wall([(2.4,6.6),(2.4,CT)],T)          # kitchen/bath | hall
wall([(0.0,CT),(XM,CT)],T)            # bedroom bottom
lab((2.4,3.4),'living',0)
lab((1.3,7.7),'kitchen',0)
lab((3.5,8.3),'corridor',0)
lab((1.3,9.5),'bathroom',0)
lab((4.5,11.8),'bedroom',0)
lab((4.5,14.4),'balcony',0)
door((X0,5.8),0.95,'entrance')
door((1.3,6.6),0.8,'room')            # living->kitchen
door((3.5,6.6),0.8,'room')            # living->hall
door((2.4,9.5),0.8,'room')            # hall->bath
door((3.5,CT),0.8,'room')             # hall->bedroom
door((4.5,YBAL),0.8,'room')           # bedroom->balcony

# ---- unit2 ----
wall([(X2,6.6),(17.5,6.6)],T)         # living top
wall([(15.2,6.6),(15.2,CT)],T)        # hall | kitchen/bath
wall([(15.2,8.6),(17.5,8.6)],T)       # kitchen | bath
wall([(XM,CT),(17.5,CT)],T)           # bedroom bottom
wall([(X2,CB),(X2,CT)],TD)            # flank store | strip hall
lab((15.3,3.4),'living',2)
lab((16.2,7.7),'kitchen',2)
lab((14.3,8.3),'corridor',2)
lab((16.2,9.5),'bathroom',2)
lab((12.8,11.8),'bedroom',2)
lab((12.8,14.4),'balcony',2)
lab((12.0,8.3),'storeroom',2)         # east flank store
door((X2,5.8),0.95,'entrance')
door((16.2,6.6),0.8,'room')           # living->kitchen
door((14.3,6.6),0.8,'room')           # living->hall
door((15.2,9.5),0.8,'room')           # hall->bath
door((14.3,CT),0.8,'room')            # hall->bedroom
door((12.8,YBAL),0.8,'room')          # bedroom->balcony
door((X2,8.0),0.8,'room')             # hall->flank store

# ---- unit1 studio (south-middle) ----
wall([(10.0,0.0),(10.0,YB)],T)        # living | kitchen/bath/hall
wall([(10.0,2.6),(X2,2.6)],T)         # kitchen top
wall([(11.8,2.6),(11.8,YB)],T)        # hall | bath
lab((7.3,2.8),'living',1)
lab((11.7,1.4),'kitchen',1)
lab((10.9,3.9),'corridor',1)          # hall
lab((12.7,3.9),'bathroom',1)
door((8.6,YB),0.95,'entrance')
door((10.0,1.4),0.8,'room')           # living->kitchen
door((10.0,3.9),0.8,'room')           # living->hall
door((11.8,3.9),0.8,'room')           # hall->bath

# public corridor label
lab((8.6,5.8),'corridor')
door((8.6,CB),0.95,'room')            # corridor->staircase

# ---- compute ----
def band(path,t):
    return LineString(path).buffer(t/2.0, cap_style=2, join_style=2) if t>0 else None
bands=[band(p,t) for p,t in W]
wallunion=unary_union([b for b in bands if b])
free=interior.difference(wallunion).difference(core_union)
polys=[p for p in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if p.area>0.05]
rooms=[]
for p in polys:
    f=None
    for pt,t,unit in LB:
        if p.contains(Point(pt)): f=(t,unit); break
    rooms.append((p,f))
unit_net={0:0,1:0,2:0}; unit_rooms={0:[],1:[],2:[]}
unused=0
for p,f in rooms:
    if f is None:
        unused+=p.area; print('UNUSED %.2f'%p.area, tuple(round(x,2) for x in p.bounds))
    else:
        t,unit=f
        if unit is not None:
            unit_rooms[unit].append((t,p))
            if t!='balcony': unit_net[unit]+=p.area
        print('%-9s u%s %.2f'%(t,str(unit),p.area))
print('NET',{k:round(v,2) for k,v in unit_net.items()},'targets',{0:68,1:38,2:69})
print('unused %.2f'%unused)
corridor_area=sum(p.area for p,f in rooms if f and f[0]=='corridor' and f[1] is None)
print('public corridor %.2f cap %.2f'%(corridor_area,0.087*ol.area))
cov=sum(p.area for p,f in rooms if f)+core_union.area+wallunion.area+(ol.area-interior.area)
print('coverage %.1f%%'%(100*cov/ol.area))
# room counts
for uu in (0,1,2):
    types=[t for t,p in unit_rooms[uu]]
    nbed=types.count('bedroom'); nliv=types.count('living'); nkit=types.count('kitchen')
    print('unit',uu,'rooms conv',nbed+nliv+0.5*nkit,'types',types)

# ---- rule checks ----
def minrect(p):
    r=p.minimum_rotated_rectangle
    xs,ys=r.exterior.coords.xy
    import math as m
    edges=[m.hypot(xs[i+1]-xs[i],ys[i+1]-ys[i]) for i in range(4)]
    return min(edges),max(edges)
outline_b=ol.boundary
print('--- proportion / area checks ---')
for p,f in rooms:
    if not f: continue
    t,unit=f
    if t in ('bedroom','living'):
        s,l=minrect(p); print('%s u%s prop short/long=%.3f (>=0.37) area=%.2f'%(t,unit,s/l,p.area))
    if t=='kitchen':
        s,l=minrect(p); print('kitchen u%s fill=%.3f(>=0.759) long/short=%.2f area=%.2f'%(unit,p.area/(s*l),l/s,p.area))
    if t=='bathroom':
        s,l=minrect(p); print('bath u%s short=%.2f(>=1.26) area=%.2f'%(unit,s,p.area))
# facade length per bedroom/living
balconies={u:[p for tt,p in unit_rooms[u] if tt=='balcony'] for u in (0,1,2)}
print('--- facade / glazing ---')
for p,f in rooms:
    if not f: continue
    t,unit=f
    if t in ('bedroom','living') and unit is not None:
        fac=p.boundary.intersection(interior.boundary.buffer(0.06)).length
        bal=0
        for bp in balconies[unit]:
            bal+=p.boundary.intersection(bp.boundary.buffer(0.06)).length
        total=fac+bal
        print('%s u%s facade=%.2f balcony=%.2f glazing_ok=%s area/14=%.2f'%(t,unit,fac,bal,total*1.4>=p.area/10,p.area/14))
# alignment of unit room edges
import math as m
def edge_dirs(p):
    cs=list(p.exterior.coords); out=[]
    for i in range(len(cs)-1):
        dx,dy=cs[i+1][0]-cs[i][0],cs[i+1][1]-cs[i][1]; ln=m.hypot(dx,dy)
        if ln>0.5: out.append((m.degrees(m.atan2(dy,dx))%90,ln))
    return out
# main direction ~ 0 in local frame (since we rotated). check within 2 deg of 0 mod 90
tot=0; aligned=0
for p,f in rooms:
    if f and f[1] is not None:
        for ang,ln in edge_dirs(p):
            tot+=ln
            d=min(ang,90-ang)
            if d<=2: aligned+=ln
print('alignment %.1f%% (>=73.2)'%(100*aligned/tot))
# min interior angle for bed/living/kitchen
print('--- min angles ---')
for p,f in rooms:
    if f and f[0] in ('bedroom','living','kitchen'):
        cs=list(p.exterior.coords)[:-1]; n=len(cs); mn=180
        for i in range(n):
            a=cs[(i-1)%n]; b=cs[i]; c=cs[(i+1)%n]
            v1=(a[0]-b[0],a[1]-b[1]); v2=(c[0]-b[0],c[1]-b[1])
            ang=m.degrees(m.acos(max(-1,min(1,(v1[0]*v2[0]+v1[1]*v2[1])/(m.hypot(*v1)*m.hypot(*v2))))))
            # interior angle: determine convexity via cross
            cross=v1[0]*v2[1]-v1[1]*v2[0]
            ia=ang if cross<0 else 360-ang
            mn=min(mn,ia)
        print('%s u%s min_angle=%.1f'%(f[0],f[1],mn))

# ---- output JSON (global) ----
def r2(p): return [round(p[0],2),round(p[1],2)]
out={'facade':FACADE,'walls':[],'labels':[],'doors':[]}
for path,t in W:
    out['walls'].append({'path':[r2(L2G(p)) for p in path],'thickness':t})
for pt,t,unit in LB:
    d={'at':r2(L2G(pt)),'type':t}
    if unit is not None: d['unit']=unit
    out['labels'].append(d)
for pt,w,k in DR:
    out['doors'].append({'at':r2(L2G(pt)),'width':w,'kind':k})
json.dump(out,open('layout.json','w'))
print('wrote layout.json')
