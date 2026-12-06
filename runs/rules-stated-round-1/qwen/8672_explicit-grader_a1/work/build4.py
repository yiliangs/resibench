from geo import *
from shapely.geometry import Polygon as P, LineString as LS, Point
from shapely.ops import unary_union
import json, math

TB=10.30; TC=18.00; TT=19.60; FAC=0.25
def rect(s0,s1,t0,t1): return P([xy(s0,t0),xy(s1,t0),xy(s1,t1),xy(s0,t1)])
cores=[]
for core in INPUT['cores']:
    pts=core['polygon']
    if isinstance(pts,dict): pts=pts['exterior']
    cores.append(P(pts))
CORES=unary_union(cores)
rooms={}
def add(u,s0,s1,t0,t1,ty): rooms.setdefault(u,[]).append([s0,s1,t0,t1,ty])

add(None,7.79,48.15,TC,TT,'corridor')

# UNIT 2 (3.5)
add(2,-1.79,2.60,TB,15.60,'living')
add(2,2.60,5.00,TB,15.60,'bedroom')
add(2,5.00,7.20,TB,15.60,'bedroom')
add(2,7.20,7.79,TB,15.60,'dining')
add(2,-1.79,7.79,15.60,16.60,'corridor')
add(2,-1.79,2.60,16.60,19.00,'kitchen')
add(2,-1.79,2.60,19.00,22.67,'dining')
add(2,2.60,5.00,16.60,19.00,'bathroom')
add(2,2.60,5.00,19.00,22.67,'dining')
add(2,5.00,7.79,16.60,22.67,'dining')

# UNIT 0 (2.5)
add(0,7.79,9.30,TB,15.20,'storeroom')
add(0,9.30,11.97,TB,15.20,'dining')
add(0,11.97,16.00,TB,15.20,'living')
add(0,16.00,19.80,TB,15.20,'bedroom')
add(0,11.97,19.80,15.20,16.40,'corridor')
add(0,11.97,14.47,16.40,TC,'kitchen')
add(0,14.47,16.47,16.40,TC,'bathroom')
add(0,16.47,17.57,16.40,TC,'storeroom')
add(0,17.57,19.80,16.40,TC,'dining')

# UNIT 1 (1.5 studio)
add(1,19.80,23.20,TB,14.80,'living')
add(1,23.20,25.85,TB,14.80,'dining')
add(1,19.80,21.80,14.80,16.00,'dining')
add(1,19.80,21.80,16.00,TC,'kitchen')
add(1,21.80,24.05,14.80,TC,'corridor')
add(1,24.05,25.85,14.80,16.00,'storeroom')
add(1,24.05,25.85,16.00,TC,'bathroom')
add(1,25.85,27.30,TB,14.79,'storeroom')

# UNIT 3 (1.5 studio)
add(3,27.30,29.75,TB,14.79,'kitchen')
add(3,29.75,30.60,TB,14.79,'dining')
add(3,30.60,33.00,TB,15.20,'living')
add(3,33.00,35.00,TB,15.20,'dining')
add(3,30.05,32.05,15.20,TC,'dining')
add(3,32.05,33.40,15.20,TC,'corridor')
add(3,33.40,35.00,15.20,16.40,'storeroom')
add(3,33.40,35.00,16.40,TC,'bathroom')

# UNIT 4 (1.5 studio)
add(4,36.60,40.00,TB,14.80,'living')
add(4,40.00,43.91,TB,14.80,'dining')
add(4,36.60,38.60,14.80,16.00,'dining')
add(4,36.60,38.60,16.00,TC,'kitchen')
add(4,38.60,42.11,14.80,TC,'corridor')
add(4,42.11,43.91,14.80,16.00,'storeroom')
add(4,42.11,43.91,16.00,TC,'bathroom')

# UNIT 5 (3.5)
add(5,43.91,48.80,TB,14.75,'dining')
add(5,48.80,51.80,TB,15.00,'living')
add(5,51.80,54.40,TB,15.00,'bedroom')
add(5,54.40,57.67,TB,15.00,'bedroom')
add(5,48.15,57.67,15.00,16.20,'corridor')
add(5,48.15,51.00,16.20,20.00,'dining')
add(5,51.00,53.50,16.20,20.00,'kitchen')
add(5,53.50,55.50,16.20,20.00,'bathroom')
add(5,55.50,57.67,16.20,20.00,'storeroom')

room_polys=[]; rid=0
for u,rs in rooms.items():
    for (s0,s1,t0,t1,ty) in rs:
        r=rect(s0,s1,t0,t1)
        if u in (2,5): r=r.intersection(OUT)
        room_polys.append((r,u,ty,rid)); rid+=1
lines=[r.boundary for r,u,ty,i in room_polys]
noded=unary_union(lines)
edges=list(noded.geoms) if noded.geom_type=='MultiLineString' else [noded]
def rooms_at(pt): return [(u,ty,i) for r,u,ty,i in room_polys if r.covers(pt)]
walls_out=[]; seen=set()
for e in edges:
    cs=list(e.coords)
    for a,b in zip(cs[:-1],cs[1:]):
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        dx=b[0]-a[0]; dy=b[1]-a[1]; ln=math.hypot(dx,dy)
        if ln<1e-6: continue
        nx=-dy/ln*0.02; ny=dx/ln*0.02
        r1=rooms_at(Point(mid[0]+nx,mid[1]+ny)); r2=rooms_at(Point(mid[0]-nx,mid[1]-ny))
        u1=r1[0][0] if r1 else 'out'; u2=r2[0][0] if r2 else 'out'
        if u1=='out' and u2=='out': continue
        key=(round(a[0],3),round(a[1],3),round(b[0],3),round(b[1],3))
        rk=(round(b[0],3),round(b[1],3),round(a[0],3),round(a[1],3))
        if key in seen or rk in seen: continue
        seen.add(key)
        th=0.20 if (u1!=u2 and u1!='out' and u2!='out') else 0.12
        walls_out.append(([a,b],th))
filt=[]
for seg,th in walls_out:
    m=Point((seg[0][0]+seg[1][0])/2,(seg[0][1]+seg[1][1])/2)
    if OUT.boundary.distance(m)<0.06: continue
    filt.append((seg,th))
walls_out=filt

extra=[]
def EW(p,th): extra.append((p,th))
EW([(7.79,14.76),(11.97,14.76)],0.15)
EW([(7.79,14.76),(7.79,TC)],0.20)
EW([(11.97,14.76),(11.97,TC)],0.20)
EW([(25.85,14.79),(30.05,14.79)],0.15)
EW([(25.85,14.79),(25.85,TC)],0.20)
EW([(30.05,14.79),(30.05,TC)],0.20)
EW([(43.91,14.75),(48.15,14.75)],0.15)
EW([(43.91,14.75),(43.91,TC)],0.20)
EW([(48.15,14.75),(48.15,TC)],0.20)
EW([(7.79,TC),(48.15,TC)],0.15)
EW([(7.79,TC),(7.79,TT)],0.20)
EW([(48.15,TC),(48.15,TT)],0.20)
EW([(7.79,TB),(7.79,20.84)],0.20)
EW([(27.30,TB),(27.30,14.79)],0.20)
EW([(43.91,TB),(43.91,14.75)],0.20)
EW([(52.60,20.00),(57.67,20.00)],0.15)
EW([(19.80,TB),(19.80,TC)],0.20)
EW([(35.00,TB),(35.00,TC)],0.20)
EW([(36.60,TB),(36.60,TC)],0.20)

doors=[]
def D(s,t,w,k): doors.append((s,t,w,k))
D(10.70,TC,1.20,'room'); D(27.10,TC,1.20,'room'); D(45.20,TC,1.20,'room')
D(7.79,19.00,0.95,'entrance')
D(18.70,TC,0.95,'entrance')
D(23.00,TC,0.95,'entrance')
D(32.70,TC,0.95,'entrance')
D(40.00,TC,0.95,'entrance')
D(48.15,18.70,0.95,'entrance')
# u2
D(6.50,16.60,0.80,'room'); D(1.00,15.60,0.80,'room'); D(3.80,15.60,0.80,'room')
D(6.10,15.60,0.80,'room'); D(7.50,15.60,0.80,'room'); D(1.00,16.60,0.80,'room')
D(3.80,16.60,0.80,'room'); D(5.00,20.00,0.80,'room'); D(2.60,20.00,0.80,'room')
D(1.00,19.00,0.80,'room')
# u0
D(13.50,15.20,0.80,'room'); D(17.50,15.20,0.80,'room'); D(13.20,16.40,0.80,'room')
D(15.47,16.40,0.80,'room'); D(17.00,16.40,0.80,'room'); D(18.70,16.40,0.80,'room')
D(11.97,12.50,0.80,'room'); D(9.30,12.50,0.80,'room')
# u1
D(22.50,14.80,0.80,'room'); D(23.60,14.80,0.80,'room'); D(21.80,16.50,0.80,'room')
D(24.05,16.50,0.80,'room'); D(24.05,15.40,0.80,'room'); D(20.80,14.80,0.80,'room')
D(25.85,12.50,0.80,'room')
# u3
D(32.50,15.20,0.80,'room'); D(33.20,15.20,0.80,'room'); D(32.05,16.50,0.80,'room')
D(33.40,16.80,0.80,'room'); D(33.40,15.80,0.80,'room'); D(31.00,15.20,0.80,'room')
D(30.60,12.50,0.80,'room'); D(29.75,12.50,0.80,'room')
# u4
D(39.30,14.80,0.80,'room'); D(41.00,14.80,0.80,'room'); D(38.60,16.50,0.80,'room')
D(42.11,16.50,0.80,'room'); D(42.11,15.40,0.80,'room'); D(37.60,14.80,0.80,'room')
# u5
D(50.00,15.00,0.80,'room'); D(53.00,15.00,0.80,'room'); D(56.00,15.00,0.80,'room')
D(49.50,16.20,0.80,'room'); D(52.20,16.20,0.80,'room'); D(54.50,16.20,0.80,'room')
D(56.50,16.20,0.80,'room'); D(48.80,12.50,0.80,'room')

def clip(path):
    ls=LS([xy(s,t) for s,t in path]); inter=ls.intersection(OUT)
    if inter.is_empty: return [xy(*p) for p in path]
    if inter.geom_type=='LineString': return list(inter.coords)
    if inter.geom_type=='MultiLineString': return list(max(inter.geoms,key=lambda g:g.length).coords)
    return [xy(*p) for p in path]
def r2(p): return [round(p[0],2),round(p[1],2)]
ow=[]
for seg,th in walls_out:
    a=st(*seg[0]); b=st(*seg[1]); cp=clip([a,b])
    if len(cp)>=2: ow.append({'path':[r2(p) for p in cp],'thickness':th})
for path,th in extra:
    ow.append({'path':[r2(p) for p in clip(path)],'thickness':th})
ol=[]
for r,u,ty,i in room_polys:
    c=r.representative_point(); d={'at':r2((c.x,c.y)),'type':ty}
    if u is not None: d['unit']=u
    ol.append(d)
od=[{'at':r2(xy(s,t)),'width':w,'kind':k} for s,t,w,k in doors]
json.dump({'facade':FAC,'walls':ow,'labels':ol,'doors':od},open('/home/agent/work/layout.json','w'))
print('walls',len(ow),'labels',len(ol),'doors',len(od))
