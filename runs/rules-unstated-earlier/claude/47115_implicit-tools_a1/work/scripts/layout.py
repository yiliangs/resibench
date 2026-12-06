import sys; sys.path.insert(0,'/home/agent/work/scripts')
from build import *
P=Plan()
def R(*bs): return unary_union([box(*b) for b in bs])
def unit(u,region,rooms,opens=()):
    P.units.append(dict(unit=u,region=region,rooms=[(f'{u}.{n}',t,g) for (n,t,g) in rooms]))
    for a,b in opens: P.open.add(frozenset((f'{u}.{a}',f'{u}.{b}')))
def door(a,b,hint,kind='room',w=0.8):
    P.doors.append((a,b,kind,w,hint))
ST={'W':5,'A':0,'B':2,'C':6}; EL={'W':3,'A':1,'B':4,'C':7}
# ---------------- parameters
X6=10.6; XL=4.4
LsA,DA,RsA=14.3,19.11,24.6
LsB,DB,RsB=30.6,35.44,40.93   # studio bodies core B
LsC,DC,RsC=47.18,52.45,57.9
# ---------------- public lobby W
P.pub.append(('lobbyW',R((XL,23.4,X6,25.2),(7.55,25.09,X6,29))))
door('lobbyW',ST['W'],(5.5,25.09))
# ---------------- studios (priority)
def studio(u,L,Dv,Rr,yE,s0,s1,side,kx):
    hall=R((s0,22.6,s1,26))
    if side=='W':
        reg=R((L,15,Dv,yE),(s0,yE,s1+0.4,26))
        bath=R((s0-2.0,kx,s0,yE)); kit=R((L,kx-1.0,L+1.4,yE))
    else:
        reg=R((Dv,15,Rr,yE),(s0-0.4,yE,s1,26),(Dv,yE-0.05,s0,yE+0.3))
        bath=R((s1,kx,min(Rr,s1+2.1),yE)); kit=R((Dv,kx,s0,yE))
    unit(u,reg,[('hall','corridor',hall),('bath','bathroom',bath),('kit','kitchen',kit),('liv','living','rest')],opens=[('kit','liv')])
    return reg
studio(9, LsA,DA,RsA,23.72,17.55,19.11,'W',21.3)
studio(10,LsA,DA,RsA,23.72,20.63,22.46,'E',21.3)
studio(11,LsB,DB,RsB,23.75,33.63,35.44,'W',21.3)
studio(12,LsB,DB,RsB,23.75,36.87,38.67,'E',21.3)
studio(13,LsC,DC,RsC,23.67,49.93,51.71,'W',21.3)
for u,st,hint in [(9,'A',(18.3,25.27)),(10,'A',(21.5,25.27)),(11,'B',(34.5,25.27)),(12,'B',(37.8,25.27)),(13,'C',(50.8,25.22))]:
    door(f'{u}.hall',ST[st],hint,'entrance',0.9)
    # bath and living doors
SX={9:18.33,10:21.545,11:34.535,12:37.77,13:50.82}
for u in (9,10,11,12,13):
    door(f'{u}.hall',f'{u}.bath',(0,23.15)); door(f'{u}.hall',f'{u}.liv',(SX[u],22.6))
# ---------------- u5 wing
unit(5,R((-6,27.83,6,37),(-6,27.3,-0.3,27.83),(0.7,27.5,6,27.83)),[
  ('bed1','bedroom',R((-6,31.7,-1.4,37))),
  ('bed2','bedroom',R((-6,27.3,-1.4,31.7))),
  ('hall','corridor',R((-1.4,27.3,0.0,33.0),(0.0,27.5,2.0,29.2))),
  ('bath','bathroom',R((0.0,29.2,2.4,31.6))),
  ('kit','kitchen',R((2.0,27.83,6,29.9))),
  ('liv','living','rest')],opens=[('kit','liv')])
door('5.hall',ST['W'],(1.35,27.83),'entrance',1.0)
door('5.hall','5.bed1',(-1.4,32.35)); door('5.hall','5.bed2',(-1.4,28.6))
door('5.hall','5.bath',(0.0,30.4)); door('5.hall','5.liv',(-0.7,33.0))
# ---------------- u8 column
unit(8,R((-6,15,-0.3,27.83),(-0.3,25.0,0.8,27.83),(-0.3,23.4,1.4,25.09)),[
  ('liv','living',R((-6,15,-0.3,22.6))),
  ('kit','kitchen',R((-6,22.6,-2.2,25.0))),
  ('bath','bathroom',R((-6,25.0,-2.2,27.83))),
  ('st2','storeroom',R((-0.3,23.0,1.4,25.09))),
  ('store','storeroom',R((-1.1,26.3,0.8,27.83))),
  ('hall','corridor','rest')],opens=[('kit','liv')])
door('8.hall',ST['W'],(0.69,25.7),'entrance',1.0)
door('8.hall','8.liv',(-1.25,22.6)); door('8.hall','8.kit',(-2.2,24.0))
door('8.hall','8.bath',(-2.2,26.0)); door('8.hall','8.st2',(-0.3,24.2)); door('8.hall','8.store',(-0.3,26.3))
# ---------------- u6 SW
unit(6,R((-0.3,15,X6,23.4),(2.4,23.4,XL,25.2)),[
  ('bed','bedroom',R((-0.3,15,3.4,21.4))),
  ('bath','bathroom',R((-0.3,21.4,2.2,23.4))),
  ('hall','corridor',R((2.2,21.4,4.5,23.4),(2.4,23.4,XL,25.2))),
  ('kit','kitchen',R((4.5,21.6,7.2,23.4))),
  ('liv','living','rest')],opens=[('kit','liv')])
door('6.hall','lobbyW',(XL,24.25),'entrance',1.0)
door('6.hall','6.bed',(2.8,21.4)); door('6.hall','6.bath',(2.2,22.4)); door('6.hall','6.liv',(4.0,21.4))
# ---------------- u1 WA
unit(1,R((X6,15,18.64,31)),[
  ('liv','living',R((X6,15,LsA,23.0))),
  ('bed','bedroom',R((X6,24.9,14.4,31))),
  ('bath','bathroom',R((15.3,23.72,17.6,26.0))),
  ('store','storeroom',R((17.04,26.9,18.7,31))),
  ('kit','kitchen',R((14.4,26.0,17.6,31))),
  ('hall','corridor','rest')])
door('1.hall','lobbyW',(X6,24.15),'entrance',1.0)
door('1.hall','1.liv',(12.4,23.0)); door('1.hall','1.bed',(12.0,24.9)); door('1.hall','1.bath',(15.3,24.6))
door('1.hall','1.kit',(14.85,26.0)); door('1.kit','1.store',(17.04,27.6))
# ---------------- EA / EB (L units east of core)
def Lunit(u,x0,xc,xh,Rs,Xs,yE,st,nook0,xb):
    unit(u,R((nook0,26.9,xb,31),(x0-0.3,yE,xc,27.0),(Rs,15,Xs,yE)),[
      ('bed','bedroom',R((nook0,26.9,xb,31))),
      ('hall','corridor',R((x0-0.3,yE,xh,27.0))),
      ('bath','bathroom',R((xh,24.4,xc,27.0))),
      ('kit','kitchen',R((xh,22.4,xc,24.4))),
      ('liv','living','rest')],opens=[('kit','liv'),('hall','kit')])
    door(f'{u}.hall',ST[st],(x0,26.15),'entrance',1.0)
    door(f'{u}.hall',f'{u}.bed',((x0+xh)/2,27.0)); door(f'{u}.hall',f'{u}.bath',(xh,25.9))
XAs=LsB; xcA=25.9; xbA=25.2
Lunit(0,22.46,xcA,24.0,RsA,XAs,23.72,'A',21.5,xbA)
XBs=LsC; xcB=42.11; xbB=41.2
Lunit(3,38.67,xcB,40.21,RsB,XBs,23.75,'B',37.6,xbB)
# ---------------- WB / WC (north block units west of core)
def Nunit(u,xc,xl,yE,xr,nook1,st,xb,dy):
    # xc: west edge; xl: liv/kitchen right edge; xr: landing west edge
    unit(u,R((xc,yE,nook1,31),(xb,27.0,xc,31)),[
      ('liv','living',R((xb,27.0,xl,31),(xc,26.2,xl,27.0))),
      ('kit','kitchen',R((xc,15,xl,26.2))),
      ('bed','bedroom',R((xl,27.2,nook1,31))),
      ('bath','bathroom',R((xl,15,xr-1.2,25.6))),
      ('store','storeroom',R((xr-1.2,15,xr,25.6))),
      ('hall','corridor','rest')],opens=[('kit','liv')])
    door(f'{u}.hall',ST[st],(xr,dy),'entrance',1.0)
    door(f'{u}.hall',f'{u}.bed',((xl+xr)/2,27.2)); door(f'{u}.hall',f'{u}.bath',(xl+1.2,25.6))
    door(f'{u}.hall',f'{u}.liv',(xl,26.7)); door(f'{u}.hall',f'{u}.store',(xr-0.6,25.6))
Nunit(2,xcA,29.9,23.72,33.63,34.74,'B',xbA,26.3)
Nunit(4,xcB,46.1,23.67,49.93,51.01,'C',xbB,26.15)
# ---------------- core C east: EC south (u7), SEC north-east studio (u14)
unit(7,R((52.45,15,62,23.67),(52.45,23.6,53.2,23.9),(52.8,23.67,55.08,25.22),(55.08,23.67,62,25.65),(57.5,25.6,62,26.0)),[
  ('hall','corridor',R((53.2,22.6,55.08,25.22))),
  ('bath','bathroom',R((55.08,23.67,57.5,26.0))),
  ('kit','kitchen',R((57.5,23.67,62,26.0))),
  ('bed','bedroom',R((52.45,15,55.6,22.6),(52.45,22.6,53.2,23.67))),
  ('liv','living','rest')],opens=[('kit','liv')])
door('7.hall',ST['C'],(54.14,25.22),'entrance',1.0)
door('7.hall','7.bed',(54.1,22.6)); door('7.hall','7.bath',(55.08,24.45)); door('7.hall','7.liv',(55.08,23.13))
unit(14,R((54.0,25.65,62,31)),[
  ('hall','corridor',R((54.0,25.65,56.6,28.3))),
  ('bath','bathroom',R((54.0,28.3,56.6,31))),
  ('kit','kitchen',R((56.6,25.65,59.4,27.2))),
  ('liv','living','rest')],opens=[('kit','liv')])
door('14.hall',ST['C'],(55.08,26.4),'entrance',0.9)
door('14.hall','14.bath',(55.5,28.3)); door('14.hall','14.liv',(56.6,27.75))

# elevator doors onto stair landings
P.elev_doors=[((19.87,25.27),0.9),((36.15,25.27),0.9),((52.45,25.22),0.9),((1.92,25.09),0.8)]
# filler walls in stair notches
P.extra_walls+= [([(21.615,26.45),(21.615,27.05)],0.17),([(18.64,26.47),(18.64,27.02)],0.22),
                 ([(37.69,26.4),(37.69,27.03)],0.22),([(34.74,26.52),(34.74,27.04)],0.22),
                 ([(54.005,26.5),(54.005,30.5)],0.17)]
