from geo import *
from shapely.geometry import Polygon as P, LineString as LS, Point
from shapely.ops import unary_union, polygonize, linemerge
import json, math

TB=10.30; TC=18.00; TT=19.60; FAC=0.30
def rect(s0,s1,t0,t1): return P([xy(s0,t0),xy(s1,t0),xy(s1,t1),xy(s0,t1)])

cores=[]
for core in INPUT['cores']:
    pts=core['polygon']
    if isinstance(pts,dict): pts=pts['exterior']
    cores.append(P(pts))
CORES=unary_union(cores)

# rooms: dict unit -> list of (s0,s1,t0,t1,type)
rooms={}
open_edges=set()  # pairs of room ids that are open (zero thickness)
def add(u,s0,s1,t0,t1,ty):
    rooms.setdefault(u,[]).append([s0,s1,t0,t1,ty])

# ---- corridor as a room (unit None) ----
add(None,7.79,48.15,TC,TT,'corridor')

# ---- UNIT 2 : left region s -1.79..7.79 ----
# clip handled later; define rooms in bounding box, clip to outline
add(2,-1.79,2.60,TB,14.60,'living')
add(2,2.60,5.20,TB,14.60,'bedroom')
add(2,5.20,7.79,TB,14.60,'bedroom')
add(2,-1.79,2.60,14.60,17.60,'kitchen')
add(2,-1.79,2.60,17.60,22.67,'dining')
add(2,2.60,5.20,14.60,22.67,'corridor')   # hall spine
add(2,5.20,7.79,14.60,17.60,'bathroom')
add(2,5.20,7.79,17.60,22.67,'storeroom')

# ---- UNIT 0 : 2.5 , main s11.97..19.8 + strip s7.79..11.97 ----
add(0,7.79,10.00,TB,14.76,'kitchen')
add(0,10.00,11.97,TB,14.76,'dining')
add(0,11.97,15.20,TB,14.76,'living')
add(0,15.20,17.50,TB,14.76,'bedroom')
add(0,17.50,19.80,TB,14.76,'bedroom')
add(0,11.97,15.20,14.76,TC,'dining')
add(0,15.20,17.50,14.76,TC,'corridor')
add(0,17.50,19.80,14.76,15.90,'storeroom')
add(0,17.50,19.80,15.90,TC,'bathroom')

# ---- UNIT 1 : 1.5 , main s19.8..25.85 + strip s25.85..28.40 ----
def one_five(u,sL,sR,strip=None):
    wl=3.4; wk=2.0; wb=1.8; mid=14.30; ht=15.60
    add(u,sL,sL+wl,TB,mid,'living')
    add(u,sL+wl,sR,TB,mid,'bedroom')
    add(u,sL,sL+wk,mid,ht,'dining')
    add(u,sL,sL+wk,ht,TC,'kitchen')
    add(u,sL+wk,sR-wb,mid,TC,'corridor')
    add(u,sR-wb,sR,mid,ht,'storeroom')
    add(u,sR-wb,sR,ht,TC,'bathroom')
one_five(1,19.80,25.85)
add(1,25.85,28.40,TB,14.79,'bedroom')   # extra bedroom? 1.5 needs 1 bedroom only -> make storeroom
rooms[1][-1][4]='storeroom'
# ---- UNIT 3 : 1.5 , main s30.05..36.6 + strip s28.40..30.05 ----
one_five(3,30.05,36.60)
add(3,28.40,30.05,TB,14.79,'storeroom')
# ---- UNIT 4 : 1.5 , main s36.6..43.91 + strip s43.91..45.50 ----
one_five(4,36.60,43.91)
add(4,43.91,45.50,TB,14.75,'storeroom')

# ---- UNIT 5 : 3.5 , right region s48.15..57.67 + strip s45.50..48.15 ----
add(5,45.50,48.15,TB,14.75,'kitchen')
add(5,48.15,52.00,TB,14.60,'living')
add(5,52.00,54.60,TB,14.60,'bedroom')
add(5,54.60,57.67,TB,14.60,'bedroom')
add(5,48.15,52.00,14.60,17.60,'corridor')
add(5,48.15,52.00,17.60,20.00,'dining')
add(5,52.00,54.60,14.60,20.00,'bathroom')
add(5,54.60,57.67,14.60,20.00,'storeroom')

# open plan edges (zero thickness): kitchen-dining within unit0/2/5 etc.
# mark by room coordinate adjacency helper later

# ================= build wall linework from room edges =================
# collect all room rectangles (clipped to outline for end units)
allrooms=[]  # (poly_st_bbox, unit, type, id)
rid=0
room_polys=[]
for u,rs in rooms.items():
    for (s0,s1,t0,t1,ty) in rs:
        r=rect(s0,s1,t0,t1)
        if u in (2,5):
            r=r.intersection(OUT)
        room_polys.append((r,u,ty,rid,s0,s1,t0,t1))
        rid+=1

# node all boundaries
lines=[]
for r,u,ty,i,*_ in room_polys:
    lines.append(r.boundary)
# add core ring walls & corridor seal as explicit later
noded=unary_union(lines)
edges=list(noded.geoms) if noded.geom_type=='MultiLineString' else [noded]

def rooms_at(pt):
    res=[]
    for r,u,ty,i,*_ in room_polys:
        if r.covers(pt):
            res.append((u,ty,i))
    return res

walls_out=[]
seen=set()
for e in edges:
    coords=list(e.coords)
    for a,b in zip(coords[:-1],coords[1:]):
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        # offset perpendicular to find adjacent rooms
        dx=b[0]-a[0]; dy=b[1]-a[1]; ln=math.hypot(dx,dy)
        if ln<1e-6: continue
        nx=-dy/ln*0.02; ny=dx/ln*0.02
        r1=rooms_at(Point(mid[0]+nx,mid[1]+ny))
        r2=rooms_at(Point(mid[0]-nx,mid[1]-ny))
        u1=r1[0][0] if r1 else 'out'
        u2=r2[0][0] if r2 else 'out'
        if u1=='out' and u2=='out': continue
        key=(round(a[0],3),round(a[1],3),round(b[0],3),round(b[1],3))
        rkey=(round(b[0],3),round(b[1],3),round(a[0],3),round(a[1],3))
        if key in seen or rkey in seen: continue
        seen.add(key)
        if u1!=u2 and u1!='out' and u2!='out':
            th=0.20
        elif u1=='out' or u2=='out':
            th=0.12   # boundary to outside(corridor/core region) handled; facade edges skipped below
        else:
            th=0.12
        walls_out.append(([a,b],th,(u1,u2)))

# remove edges that lie on facade (outline boundary) -> facade handles
facade_band=OUT.boundary.buffer(0.05)
filt=[]
for seg,th,us in walls_out:
    m=Point((seg[0][0]+seg[1][0])/2,(seg[0][1]+seg[1][1])/2)
    if OUT.boundary.distance(m)<0.06:
        continue
    filt.append((seg,th,us))
walls_out=filt

# ---- explicit seal walls: core rings, corridor ends, unit boundaries to cores ----
extra=[]
def EW(path,th): extra.append((path,th))
# core ring boxes
EW([(7.79,14.76),(11.97,14.76)],0.15)
EW([(7.79,14.76),(7.79,TC)],0.20)
EW([(11.97,14.76),(11.97,TC)],0.20)
EW([(25.85,14.79),(30.05,14.79)],0.15)
EW([(25.85,14.79),(25.85,TC)],0.20)
EW([(30.05,14.79),(30.05,TC)],0.20)
EW([(43.91,14.75),(48.15,14.75)],0.15)
EW([(43.91,14.75),(43.91,TC)],0.20)
EW([(48.15,14.75),(48.15,TC)],0.20)
# corridor bottom wall continuous
EW([(7.79,TC),(48.15,TC)],0.15)
# corridor end walls
EW([(7.79,TC),(7.79,TT)],0.20)
EW([(48.15,TC),(48.15,TT)],0.20)
# u2 east wall full
EW([(7.79,TB),(7.79,20.84)],0.20)
# u0 west below C1
EW([(7.79,TB),(7.79,14.76)],0.20)
# u1 east below C2 / u3 west
EW([(28.40,TB),(28.40,14.79)],0.20)
# u4 east below C3 / u5 west
EW([(45.50,TB),(45.50,14.75)],0.20)
# u5 shaft6 separation
EW([(52.60,20.00),(57.67,20.00)],0.15)
# unit boundary verticals main (between units) full depth
EW([(19.80,TB),(19.80,TC)],0.20)
EW([(36.60,TB),(36.60,TC)],0.20)

# ================= doors =================
doors=[]
def D(s,t,w,k): doors.append((s,t,w,k))
# corridor -> stairs
D(10.70,TC,1.20,'room')
D(27.10,TC,1.20,'room')
D(45.20,TC,1.20,'room')
# entrances
D(7.79,18.70,0.95,'entrance')   # u2
D(16.35,TC,0.95,'entrance')     # u0 hall
D(23.00,TC,0.95,'entrance')     # u1 hall (sL+wk..sR-wb =21.8..24.05)
D(33.00,TC,0.95,'entrance')     # u3 hall (32.05..34.8)
D(40.00,TC,0.95,'entrance')     # u4 hall (38.6..42.11)
D(48.15,18.70,0.95,'entrance')  # u5
# u2 internal doors
D(2.60,16.00,0.80,'room')  # hall-kitchen
D(5.20,16.00,0.80,'room')  # hall-bath
D(5.20,19.00,0.80,'room')  # hall-storage
D(3.90,14.60,0.80,'room')  # hall-bedroom1
D(6.50,14.60,0.80,'room')  # hall-bedroom2
D(1.00,14.60,0.80,'room')  # kitchen-living? living below kitchen
D(2.60,12.50,0.80,'room')  # living-bedroom1 (public living)
# u0 doors
D(16.35,14.76,0.80,'room')  # hall-bed1
D(17.50,16.50,0.80,'room')  # hall-bath/storage
D(15.20,16.00,0.80,'room')  # hall-dining(top-left)
D(13.50,14.76,0.80,'room')  # dining-living
D(16.30,12.50,0.80,'room')  # bed1-bed2? no -> living? fix: bed2 from hall not adjacent
D(10.00,12.50,0.80,'room')  # kitchen-dining
D(11.00,14.76,0.80,'room')  # dining(strip)-dining(top)?
# u1 doors
D(23.00,14.30,0.80,'room')  # hall-living/bed
D(21.80,16.50,0.80,'room')  # hall-kitchen
D(24.05,16.50,0.80,'room')  # hall-bath
D(24.05,14.90,0.80,'room')  # hall-storage
D(23.20,12.00,0.80,'room')  # living-bedroom
# u3 doors
D(33.00,14.30,0.80,'room')
D(32.05,16.50,0.80,'room')
D(34.80,16.50,0.80,'room')
D(34.80,14.90,0.80,'room')
D(33.40,12.00,0.80,'room')
# u4 doors
D(40.00,14.30,0.80,'room')
D(38.60,16.50,0.80,'room')
D(42.11,16.50,0.80,'room')
D(42.11,14.90,0.80,'room')
D(40.20,12.00,0.80,'room')
# u5 doors
D(50.00,14.60,0.80,'room')  # hall-living
D(52.00,16.00,0.80,'room')  # hall-bath
D(54.60,16.00,0.80,'room')  # bath-storage? storage from hall
D(53.30,12.50,0.80,'room')  # living-bed1
D(55.90,14.60,0.80,'room')  # bed2 from hall? hall ends 52; bed2 far
D(48.15,12.50,0.80,'room')  # kitchen-living

# ================= emit =================
def clip(path):
    ls=LS([xy(s,t) for s,t in path])
    inter=ls.intersection(OUT)
    if inter.is_empty: return [xy(*p) for p in path]
    if inter.geom_type=='LineString': return list(inter.coords)
    if inter.geom_type=='MultiLineString':
        return list(max(inter.geoms,key=lambda g:g.length).coords)
    return [xy(*p) for p in path]
def r2(p): return [round(p[0],2),round(p[1],2)]

ow=[]
for seg,th,us in walls_out:
    a=st(*seg[0]); b=st(*seg[1])
    cp=clip([a,b])
    if len(cp)>=2:
        ow.append({'path':[r2(p) for p in cp],'thickness':th})
for path,th in extra:
    cp=clip(path)
    ow.append({'path':[r2(p) for p in cp],'thickness':th})

# labels at room centroids (use bbox center clipped)
ol=[]
for r,u,ty,i,s0,s1,t0,t1 in room_polys:
    c=r.representative_point()
    d={'at':r2((c.x,c.y)),'type':ty}
    if u is not None: d['unit']=u
    ol.append(d)
od=[{'at':r2(xy(s,t)),'width':w,'kind':k} for s,t,w,k in doors]
json.dump({'facade':FAC,'walls':ow,'labels':ol,'doors':od},open('/home/agent/work/layout.json','w'))
print('walls',len(ow),'labels',len(ol),'doors',len(od))
