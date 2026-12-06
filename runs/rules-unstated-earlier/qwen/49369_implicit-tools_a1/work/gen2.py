import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union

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
def rect(s0,s1,t0,t1): return box(s0,t0,s1,t1)

# ---- tunable boundaries ----
SP_N = 28.95      # spine north wall centerline (unit south)
HALL_N = 30.45    # hall north wall
RA_N = 34.80      # row A north wall
# unit main s-ranges and tops
A=(-37.85,-28.64,39.11)
Bm=(-24.74,-16.80,42.02); Bext=(-27.14,-24.74,34.08)
C=(-16.80,-8.76,42.02)
Dm=(-4.39,2.80,42.02); Dext=(-7.26,-4.39,34.08)
Em=(2.80,11.39,42.02); Eext=(11.39,14.90,36.92)
F=(16.00,21.83,44.91)

# ================= PUBLIC CORRIDOR =================
# spine along SW facade, broken at corridor links (links align under landings)
W([[-37.85,SP_N],[-28.64,SP_N]],0.2)
W([[-27.14,SP_N],[-8.76,SP_N]],0.2)
W([[-7.26,SP_N],[14.90,SP_N]],0.2)
W([[16.00,SP_N],[21.83,SP_N]],0.2)
# link1 + landing1 (stair1): link1 s[-28.64,-27.14]
W([[-28.64,SP_N],[-28.64,35.58]],0.2)          # west (also A east wall)
W([[-27.14,SP_N],[-27.14,34.08]],0.2)          # link1 east
W([[-27.14,34.08],[-24.74,34.08]],0.2)         # landing1 south (gap at link1)
W([[-24.74,34.08],[-24.74,35.58]],0.2)         # landing1 east
W([[-28.64,35.58],[-24.74,35.58]],0.2)         # stair1 south face
# link2 + landing2 (stair2): link2 s[-8.76,-7.26]
W([[-8.76,SP_N],[-8.76,35.58]],0.2)            # link2 west (C east / stair2 west)
W([[-7.26,SP_N],[-7.26,34.08]],0.2)            # link2 east
W([[-7.26,34.08],[-4.39,34.08]],0.2)           # landing2 south (gap at link2)
W([[-4.39,34.08],[-4.39,35.58]],0.2)           # landing2 east
W([[-8.76,35.58],[-4.39,35.58]],0.2)           # stair2 south face
# link3 + landing3 (stair3): link3 s[14.90,16.00]
W([[14.90,SP_N],[14.90,36.92]],0.2)            # link3 west (E ext east)
W([[16.00,SP_N],[16.00,36.92]],0.2)            # link3 east (F west lower)
W([[11.39,36.92],[14.90,36.92]],0.2)           # landing3 south west part
W([[15.28,36.92],[16.00,36.92]],0.2)           # landing3 south east part (gap at link3)
W([[11.39,36.92],[11.39,38.46]],0.2)           # landing3 west
W([[11.39,38.46],[15.28,38.46]],0.2)           # stair3 south face
W([[15.28,38.46],[15.28,36.92]],0.2)           # landing3 east
# corridor labels
Lab(-33,28.3,'corridor'); Lab(-20,28.3,'corridor'); Lab(-12,28.3,'corridor')
Lab(-2,28.3,'corridor'); Lab(6,28.3,'corridor'); Lab(18,28.3,'corridor')
Lab(-27.9,32.0,'corridor'); Lab(-26.0,34.8,'corridor')
Lab(-8.0,32.0,'corridor'); Lab(-6.0,34.8,'corridor')
Lab(15.45,33.0,'corridor'); Lab(13.0,37.7,'corridor')

# ================= UNIT DEMISING + CORE WALLS =================
# A east wall (full, faces link1/landing1/stair1)
W([[-28.64,SP_N],[-28.64,39.11]],0.2)
# B west wall jogged around elevator1
W([[-24.74,HALL_N],[-24.74,37.29],[-24.37,37.29],[-24.37,38.84],[-24.74,38.84],[-24.74,42.02]],0.2)
# B/C, C/link2 demising
W([[-16.80,SP_N],[-16.80,42.02]],0.2)
# D west wall (faces link2/landing2/stair2) jog around elevator2 (s -6.13..-4.55 t37.33..38.84)
W([[-4.39,HALL_N],[-4.39,37.33],[-4.55,37.33],[-4.55,38.84],[-4.39,38.84],[-4.39,42.02]],0.2)
# D/E demising
W([[2.80,SP_N],[2.80,42.02]],0.2)
# E east wall main (faces stair3 west upper) + separator from E ext (hall open below)
W([[11.39,HALL_N],[11.39,42.02]],0.2)
# stair3 west face wall t38.5..44.83 at s=11.39 (above E main top 42.02 -> facade)
W([[11.39,42.02],[11.39,44.91]],0.2)
# F west wall (faces link3 / stair3 east / elevator3)
W([[16.00,SP_N],[16.00,44.91]],0.2)
# elevator3 east face s=15.61 t40.17..41.79 abuts F? F west=16.00 >15.61 gap. stair3 east s15.28 t38.5..44.83.
# wall between stair3 east and F at s=15.70 (clear of elevator3 15.61)
W([[15.70,38.46],[15.70,44.91]],0.2)
W([[15.28,38.46],[15.70,38.46]],0.2)
# shaft casings
def casing(s0,s1,t0,t1): W([[s0,t0],[s1,t0],[s1,t1],[s0,t1],[s0,t0]],0.1)
casing(-30.65,-29.85,36.10,36.40)   # shaft0 in A
casing(-26.50,-24.15,35.15,35.45)   # shaft9 in landing1
casing(-6.45,-4.00,35.15,35.50)     # shaft1 in landing2
casing(9.30,10.20,38.95,39.30)      # shaft2 in E main
casing(13.55,15.85,38.05,38.35)     # shaft3 in landing3

# ================= ROOM PARTITIONS =================
def unit_rooms(idx, w, e, top, big, ext=None, balcony=None):
    # hall south strip
    W([[w,HALL_N],[e,HALL_N]],0.1)
    Lab((w+e)/2, (SP_N+HALL_N)/2, 'corridor', idx)
    # entrance on south wall to spine
    D((w+e)/2, SP_N, 1.0, 'entrance')
    if big:
        # row A: bath 2.0 | bed1 2.75 | bed3 rest
        bw=2.0; b1=2.75
        x1=w+bw; x2=x1+b1
        W([[x1,HALL_N],[x1,RA_N]],0.1)
        W([[x2,HALL_N],[x2,RA_N]],0.1)
        W([[w,RA_N],[e,RA_N]],0.1)
        Lab(w+bw/2,(HALL_N+RA_N)/2,'bathroom',idx)
        Lab(x1+b1/2,(HALL_N+RA_N)/2,'bedroom',idx)
        Lab((x2+e)/2,(HALL_N+RA_N)/2,'bedroom',idx)
        D(w+bw/2,HALL_N,0.8,'room'); D(x1+b1/2,HALL_N,0.8,'room'); D((x2+e)/2,HALL_N,0.8,'room')
        # row B: living (e-w-2.5) + kitchen 2.5 open
        kw=2.5; xk=e-kw
        W([[xk,RA_N],[xk,top]],0.1)
        W([[xk,RA_N],[xk,top]],0.0)
        Lab((w+xk)/2,(RA_N+top)/2,'living',idx)
        Lab((xk+e)/2,(RA_N+top)/2,'kitchen',idx)
        D((w+xk)/2,RA_N,1.2,'room')
        if ext:
            ew,ee,et=ext
            W([[ew,HALL_N],[ee,HALL_N]],0.1)  # ext hall north (continue)
            W([[ew,et],[ee,et]],0.1)          # ext bedroom north
            Lab((ew+ee)/2,(HALL_N+et)/2,'bedroom',idx)
            D((ew+ee)/2,HALL_N,0.8,'room')
    else:
        # small: row A bath2.0 | bed1 | bed2 ; row B living+kitchen
        bw=2.0
        rem=e-w-bw
        b1=rem/2
        x1=w+bw; x2=x1+b1
        W([[x1,HALL_N],[x1,RA_N]],0.1)
        W([[x2,HALL_N],[x2,RA_N]],0.1)
        W([[w,RA_N],[e,RA_N]],0.1)
        Lab(w+bw/2,(HALL_N+RA_N)/2,'bathroom',idx)
        Lab(x1+b1/2,(HALL_N+RA_N)/2,'bedroom',idx)
        Lab((x2+e)/2,(HALL_N+RA_N)/2,'bedroom',idx)
        D(w+bw/2,HALL_N,0.8,'room'); D(x1+b1/2,HALL_N,0.8,'room'); D((x2+e)/2,HALL_N,0.8,'room')
        kw=2.5; xk=e-kw
        if balcony:
            bt=balcony
            W([[w,bt],[e,bt]],0.1)
            W([[xk,RA_N],[xk,bt]],0.0)
            Lab((w+xk)/2,(RA_N+bt)/2,'living',idx)
            Lab((xk+e)/2,(RA_N+bt)/2,'kitchen',idx)
            Lab((w+e)/2,(bt+top)/2,'balcony',idx)
            D((w+xk)/2,RA_N,1.2,'room')
            D((w+e)/2,bt,1.0,'room')
        else:
            W([[xk,RA_N],[xk,top]],0.1)
            W([[xk,RA_N],[xk,top]],0.0)
            Lab((w+xk)/2,(RA_N+top)/2,'living',idx)
            Lab((xk+e)/2,(RA_N+top)/2,'kitchen',idx)
            D((w+xk)/2,RA_N,1.2,'room')

# A = unit1 (85) small with balcony
unit_rooms(1, A[0],A[1],A[2], False, balcony=38.11)
# B = unit0 (111) big + ext
unit_rooms(0, Bm[0],Bm[1],Bm[2], True, ext=Bext)
# C = unit3 (86) small
unit_rooms(3, C[0],C[1],C[2], False)
# D = unit2 (109) big + ext
unit_rooms(2, Dm[0],Dm[1],Dm[2], True, ext=Dext)
# E = unit4 (110) big + ext
unit_rooms(4, Em[0],Em[1],Em[2], True, ext=Eext)
# F = unit5 (84) small
unit_rooms(5, F[0],F[1],F[2], False)

# A entrance better on east wall to link1; remove south entrance for A, add east
# (handled generally below by overriding)

# ================= OUTPUT =================
def overshoot(p):
    s,t=p
    if abs(s+37.85)<0.02: s=-38.2
    if abs(s-21.83)<0.02: s=22.2
    if abs(t-39.11)<0.02 or abs(t-42.02)<0.02 or abs(t-44.91)<0.02: t+=0.3
    if abs(t-27.65)<0.02: t-=0.3
    return (s,t)
def rpath(path): return [[R(v) for v in inv(overshoot(p))] for p in path]
out={"facade":FAC,
 "walls":[{"path":rpath(p),"thickness":th} for p,th in walls],
 "labels":[{"at":[R(v) for v in inv((s,t))],"type":ty,**({"unit":un} if un is not None else {})} for s,t,ty,un in labels],
 "doors":[{"at":[R(v) for v in inv((s,t))],"width":w,"kind":k} for s,t,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)

# ================= VERIFY =================
from shapely.ops import split, polygonize
rw=[]; zlines=[]
for wl in out['walls']:
    pts=[fwd(p) for p in wl['path']]
    if wl['thickness']==0:
        zlines.append(LineString(pts)); continue
    rw.append(LineString(pts).buffer(wl['thickness']/2,cap_style=2,join_style=2))
facband=outline.difference(inner)
solid=unary_union(rw+[facband,core_union])
free=inner.difference(solid)
arr=unary_union([free.boundary]+zlines)
rooms=[g for g in polygonize(arr) if g.area>0.3 and free.contains(g.representative_point())]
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
    rm,tg=prog[i]
    print('unit%d net %.1f target %d diff %+.1f | %s'%(i,tot[i],tg,tot[i]-tg,cnt[i]))
labpts=[Point(fwd(lb['at'])) for lb in out['labels']]
for g in rooms:
    if not any(g.contains(p) for p in labpts):
        print('UNLABELLED %.2f'%g.area, tuple(round(v,2) for v in g.bounds))
print('total net %.1f'%sum(tot.values()))
