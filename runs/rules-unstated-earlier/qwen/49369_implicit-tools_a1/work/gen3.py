import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, polygonize

data = json.load(open('/home/agent/work/input.json'))
dx, dy = 29.04-23.76, 32.26-39.76
L = math.hypot(dx, dy); u=(dx/L,dy/L); n=(-u[1],u[0])
def fwd(p): return (u[0]*p[0]+u[1]*p[1], n[0]*p[0]+n[1]*p[1])
def inv(p): return (u[0]*p[0]+n[0]*p[1], u[1]*p[0]+n[1]*p[1])
def R(x): return round(x+1e-9, 2)
outline = Polygon([fwd(p) for p in data['outline']])
cores=[]
for c in data['cores']:
    p=c['polygon']
    g=Polygon([fwd(q) for q in p['exterior']],[[fwd(q) for q in h] for h in p.get('holes',[])]) if isinstance(p,dict) else Polygon([fwd(q) for q in p])
    cores.append(g)
core_union=unary_union(cores)
FAC=0.3
inner=outline.buffer(-FAC, join_style=2)

walls=[]; labels=[]; doors=[]
def W(path,th): walls.append((path,th))
def Lab(s,t,ty,un=None): labels.append((s,t,ty,un))
def D(s,t,w,k): doors.append((s,t,w,k))

# ---- tunable ----
SP=28.95; HN=30.45; RA=34.80          # west grid
SPE=31.84; HNE=33.34; RAE=37.69      # east grid (F)
b=-16.43        # B/C boundary
d=3.10          # D/E boundary
A_bt=38.61      # A balcony wall
C_bt=40.85      # C balcony wall
A=(-37.85,-28.64,39.11)
Bm=(-24.74,b,42.02); Bext=(-27.14,-24.74,34.08)
C=(b,-8.76,42.02)
Dm=(-4.39,d,42.02); Dext=(-7.56,-4.39,34.08)
Em=(d,11.39,42.02); Eext=(11.39,12.60,36.92)
F=(15.28,21.83,44.91); Fext=(13.78,15.28,36.92)

# ================= PUBLIC CORRIDOR =================
# spine west (gaps at link1[-28.64,-27.14], link2[-8.76,-7.56], step[11.39,12.0])
W([[-37.85,SP],[-28.64,SP]],0.2)
W([[-27.14,SP],[-8.76,SP]],0.2)
W([[-7.56,SP],[11.39,SP]],0.2)
# spine east (SW facade stepped); north wall gap at link3[12.60,13.78]
W([[12.00,30.54],[21.83,30.54]],0.2)   # south
W([[12.00,SPE],[12.60,SPE]],0.2)       # north west part
W([[13.78,SPE],[21.83,SPE]],0.2)       # north east part
# step node: vertical s[11.39,12.0] + connector s[12.0,13.0] t[30.54,31.84]
W([[11.39,SP],[11.39,HN]],0.2)         # step west lower
W([[12.00,SP],[12.00,30.54]],0.2)      # step east lower
# link1 + landing1
W([[-28.64,SP],[-28.64,35.58]],0.2)
W([[-27.14,SP],[-27.14,34.08]],0.2)
W([[-27.14,34.08],[-24.74,34.08]],0.2)
W([[-24.74,34.08],[-24.74,35.58]],0.2)
W([[-28.64,35.58],[-24.74,35.58]],0.2)
# link2 + landing2
W([[-8.76,SP],[-8.76,35.58]],0.2)
W([[-7.56,SP],[-7.56,34.08]],0.2)
W([[-7.56,34.08],[-4.39,34.08]],0.2)
W([[-4.39,34.08],[-4.39,35.58]],0.2)
W([[-8.76,35.58],[-4.39,35.58]],0.2)
# link3 + landing3 (stair3): link3 s[12.60,13.78]
W([[12.60,SPE],[12.60,36.92]],0.2)     # link3 west / E ext east
W([[13.78,SPE],[13.78,36.92]],0.2)     # link3 east / F ext west
W([[11.39,36.92],[12.60,36.92]],0.2)   # landing3 south west
W([[13.78,36.92],[15.28,36.92]],0.2)   # landing3 south east (gap at link3)
W([[11.39,36.92],[11.39,38.46]],0.2)   # landing3 west
W([[11.39,38.46],[15.28,38.46]],0.2)   # stair3 south face
# E ext south wall (faces step/spine east)
W([[11.39,SPE],[12.60,SPE]],0.2)
# corridor labels
Lab(-33,28.3,'corridor'); Lab(-20,28.3,'corridor'); Lab(-12,28.3,'corridor')
Lab(-2,28.3,'corridor'); Lab(6,28.3,'corridor'); Lab(11.7,28.3,'corridor')
Lab(11.7,30.5,'corridor'); Lab(12.5,31.2,'corridor'); Lab(18,31.2,'corridor')
Lab(-27.9,32.0,'corridor'); Lab(-26.0,34.8,'corridor')
Lab(-8.0,32.0,'corridor'); Lab(-6.0,34.8,'corridor')
Lab(13.2,34.0,'corridor'); Lab(13.0,37.7,'corridor')

# ================= DEMISING / CORE WALLS =================
W([[-28.64,SP],[-28.64,39.11]],0.2)                       # A east
W([[-24.74,HN],[-24.74,37.29],[-24.37,37.29],[-24.37,38.84],[-24.74,38.84],[-24.74,42.02]],0.2)  # B west jog elev1
W([[b,SP],[b,42.02]],0.2)                                 # B/C
W([[-4.39,HN],[-4.39,37.33],[-4.55,37.33],[-4.55,38.84],[-4.39,38.84],[-4.39,42.02]],0.2)        # D west jog elev2
W([[d,SP],[d,42.02]],0.2)                                 # D/E
W([[11.39,HN],[11.39,42.02]],0.2)                         # E main east / E ext west
W([[11.39,42.02],[11.39,44.91]],0.2)                      # stair3 west upper
W([[15.28,36.92],[15.28,44.91]],0.2)                      # F west upper (stair3 east)
W([[15.70,38.46],[15.70,44.91]],0.2)                      # clear elevator3 east
W([[15.28,38.46],[15.70,38.46]],0.2)
# seal thin strip between stair north face and NE facade
W([[-28.64,41.94],[-24.74,41.94]],0.2)
W([[-8.76,41.94],[-4.39,41.94]],0.2)
W([[11.39,44.83],[15.28,44.83]],0.2)
def casing(s0,s1,t0,t1): W([[s0,t0],[s1,t0],[s1,t1],[s0,t1],[s0,t0]],0.1)
casing(-30.65,-29.85,36.10,36.40)
casing(-26.50,-24.15,35.15,35.45)
casing(-6.45,-4.00,35.15,35.50)
casing(9.30,10.20,38.95,39.30)
casing(13.55,15.85,38.05,38.35)

# ================= ROOMS =================
def unit_rooms(idx,w,e,top,big,sp=SP,hn=HN,ra=RA,ext=None,balcony=None):
    W([[w,hn],[e,hn]],0.1)
    Lab((w+e)/2,(sp+hn)/2,'corridor',idx)
    D((w+e)/2,sp,1.0,'entrance')
    kw=2.5; xk=e-kw
    if big:
        bw=2.0; b1=2.75; x1=w+bw; x2=x1+b1
        W([[x1,hn],[x1,ra]],0.1); W([[x2,hn],[x2,ra]],0.1)
        W([[w,ra],[e,ra]],0.1)
        Lab(w+bw/2,(hn+ra)/2,'bathroom',idx)
        Lab(x1+b1/2,(hn+ra)/2,'bedroom',idx)
        Lab((x2+e)/2,(hn+ra)/2,'bedroom',idx)
        D(w+bw/2,hn,0.8,'room'); D(x1+b1/2,hn,0.8,'room'); D((x2+e)/2,hn,0.8,'room')
        W([[xk,ra],[xk,top]],0.1); W([[xk,ra],[xk,top]],0.0)
        Lab((w+xk)/2,(ra+top)/2,'living',idx)
        Lab((xk+e)/2,(ra+top)/2,'kitchen',idx)
        D(w+3.0,ra,0.9,'room')
        if ext:
            ew,ee,et=ext
            W([[ew,hn],[ee,hn]],0.1); W([[ew,et],[ee,et]],0.1)
            Lab((ew+ee)/2,(hn+et)/2,'bedroom',idx)
            D((ew+ee)/2,hn,0.8,'room')
    else:
        bw=2.0; rem=e-w-bw; b1=rem/2; x1=w+bw; x2=x1+b1
        W([[x1,hn],[x1,ra]],0.1); W([[x2,hn],[x2,ra]],0.1)
        W([[w,ra],[e,ra]],0.1)
        Lab(w+bw/2,(hn+ra)/2,'bathroom',idx)
        Lab(x1+b1/2,(hn+ra)/2,'bedroom',idx)
        Lab((x2+e)/2,(hn+ra)/2,'bedroom',idx)
        D(w+bw/2,hn,0.8,'room'); D(x1+b1/2,hn,0.8,'room'); D((x2+e)/2,hn,0.8,'room')
        if balcony:
            bt=balcony
            W([[w-0.1,bt],[e+0.15,bt]],0.1); W([[xk,ra],[xk,bt]],0.0)
            Lab((w+xk)/2,(ra+bt)/2,'living',idx)
            Lab((xk+e)/2,(ra+bt)/2,'kitchen',idx)
            Lab((w+e)/2,(bt+top)/2,'balcony',idx)
            D(w+3.0,ra,0.9,'room'); D((w+e)/2,bt,1.0,'room')
        else:
            W([[xk,ra],[xk,top]],0.1); W([[xk,ra],[xk,top]],0.0)
            Lab((w+xk)/2,(ra+top)/2,'living',idx)
            Lab((xk+e)/2,(ra+top)/2,'kitchen',idx)
            D(w+3.0,ra,0.9,'room')

unit_rooms(1,A[0],A[1],A[2],False,balcony=A_bt)
unit_rooms(0,Bm[0],Bm[1],Bm[2],True,ext=Bext)
unit_rooms(3,C[0],C[1],C[2],False,balcony=C_bt)
unit_rooms(2,Dm[0],Dm[1],Dm[2],True,ext=Dext)
unit_rooms(4,Em[0],Em[1],Em[2],True)   # E ext handled manually
unit_rooms(5,F[0],F[1],F[2],False,sp=SPE,hn=HNE,ra=RAE)
# E ext bedroom (entered from E main through wall s=11.39)
W([[Eext[0],SPE],[Eext[1],SPE]],0.1)
W([[Eext[0],Eext[2]],[Eext[1],Eext[2]]],0.1)
Lab((Eext[0]+Eext[1])/2,(SPE+Eext[2])/2,'bedroom',4)
D(11.39,34.0,0.8,'room')
# F ext storeroom (entered from F hall through wall s=15.28)
W([[15.28,SPE],[15.28,36.92]],0.1)
Lab((Fext[0]+Fext[1])/2,(SPE+Fext[2])/2,'storeroom',5)
D(15.28,32.5,0.8,'room')

# ================= OUTPUT =================
def overshoot(p):
    s,t=p
    if abs(s+37.85)<0.02: s=-38.2
    if abs(s-21.83)<0.02: s=22.2
    if abs(t-39.11)<0.02 or abs(t-42.02)<0.02 or abs(t-44.91)<0.02: t+=0.3
    if abs(t-27.65)<0.02: t-=0.3
    if abs(t-30.54)<0.02: t-=0.3
    return (s,t)
def rpath(path): return [[R(v) for v in inv(overshoot(p))] for p in path]
out={"facade":FAC,
 "walls":[{"path":rpath(p),"thickness":th} for p,th in walls],
 "labels":[{"at":[R(v) for v in inv((s,t))],"type":ty,**({"unit":un} if un is not None else {})} for s,t,ty,un in labels],
 "doors":[{"at":[R(v) for v in inv((s,t))],"width":w,"kind":k} for s,t,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)

# ================= VERIFY =================
rw=[]; zl=[]
for wl in out['walls']:
    pts=[fwd(p) for p in wl['path']]
    if wl['thickness']==0: zl.append(LineString(pts)); continue
    rw.append(LineString(pts).buffer(wl['thickness']/2,cap_style=2,join_style=2))
solid=unary_union(rw+[outline.difference(inner),core_union])
free=inner.difference(solid)
rooms=[g for g in polygonize(unary_union([free.boundary]+zl)) if g.area>0.3 and free.contains(g.representative_point())]
prog={0:(4.5,111),1:(3.5,85),2:(4.5,109),3:(3.5,86),4:(4.5,110),5:(3.5,84)}
tot={i:0.0 for i in range(6)}; cnt={i:{} for i in range(6)}
for lb in out['labels']:
    p=fwd(lb['at']); hit=[g for g in rooms if g.contains(Point(p))]
    if not hit: print('LABEL MISSES',lb); continue
    g=hit[0]
    if 'unit' in lb:
        i=lb['unit']; cnt[i][lb['type']]=cnt[i].get(lb['type'],0)+1
        if lb['type']!='balcony': tot[i]+=g.area
for i in range(6):
    rm,tg=prog[i]; print('unit%d net %.1f target %d diff %+.1f | %s'%(i,tot[i],tg,tot[i]-tg,cnt[i]))
labpts=[Point(fwd(lb['at'])) for lb in out['labels']]
for g in rooms:
    if not any(g.contains(p) for p in labpts):
        print('UNLABELLED %.2f'%g.area, tuple(round(v,2) for v in g.bounds))
print('total net %.1f'%sum(tot.values()))
