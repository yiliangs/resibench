import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from conv import OUT, COREU, CORES, compute, unit_net, to_orig, FAC

R=[]
def rm(u,t,x0,y0,x1,y1):
    if x1-x0>0.01 and y1-y0>0.01: R.append((u,t,x0,y0,x1,y1))
# unit3 L-bottom
rm(3,'bedroom',1.6,0.43,5.5,4.2); rm(3,'bedroom',1.6,4.2,5.5,7.3)
rm(3,'living',5.5,0.43,10.98,5.0); rm(3,'kitchen',5.5,5.0,7.5,7.3)
rm(3,'bathroom',7.5,5.0,9.5,7.3); rm(3,'corridor',9.5,5.0,10.98,7.3)
# unit6 L-top
rm(6,'bedroom',1.6,7.3,5.5,10.0); rm(6,'bedroom',1.6,10.0,5.5,13.98)
rm(6,'living',5.5,9.3,10.98,13.98); rm(6,'kitchen',5.5,7.3,7.5,9.3)
rm(6,'bathroom',7.5,7.3,9.5,9.3); rm(6,'corridor',9.5,7.3,10.98,9.3)
# unit1 R-bottom
rm(1,'bedroom',27.4,0.43,31.5,4.0); rm(1,'bedroom',31.5,0.43,36.85,3.5)
rm(1,'bedroom',33.0,3.5,36.85,6.52); rm(1,'living',31.5,6.52,36.85,10.4)
rm(1,'kitchen',28.6,6.52,31.5,10.4); rm(1,'bathroom',28.6,5.0,31.5,6.52)
rm(1,'bathroom',31.5,3.5,33.0,5.0); rm(1,'corridor',27.4,4.0,28.6,6.52)
rm(1,'corridor',28.6,4.0,31.5,5.0); rm(1,'corridor',31.5,5.0,33.0,6.52)
# unit0 R-top
rm(0,'living',28.6,10.4,33.0,13.98); rm(0,'kitchen',33.0,10.4,35.3,13.98)
rm(0,'bathroom',35.3,10.4,36.85,12.4); rm(0,'corridor',35.3,12.4,36.85,13.98)
# unit4 N-whole
rm(4,'bedroom',10.98,9.5,14.5,13.98); rm(4,'bedroom',14.5,9.5,18.0,13.98)
rm(4,'bedroom',23.27,9.68,27.0,13.98); rm(4,'living',18.0,9.5,21.95,13.98)
rm(4,'kitchen',18.0,7.94,20.5,9.5); rm(4,'bathroom',10.98,7.94,13.5,9.5)
rm(4,'bathroom',20.5,7.94,21.95,9.5); rm(4,'corridor',13.5,7.94,18.0,9.5)
rm(4,'corridor',21.95,9.68,23.27,13.98)
# unit2 SML
rm(2,'living',10.98,0.43,15.0,4.5); rm(2,'bedroom',15.0,0.43,17.94,4.5)
rm(2,'kitchen',10.98,4.5,13.5,6.52); rm(2,'bathroom',13.5,4.5,15.5,6.52)
rm(2,'corridor',15.5,4.5,17.94,6.52); rm(2,'corridor',13.5,4.0,15.5,4.5)
rm(2,'bedroom',17.94,0.43,18.44,1.95)
# unit5 SMR (1.5, leave spare unused)
rm(5,'living',20.43,0.43,24.0,3.5); rm(5,'kitchen',24.0,0.43,26.0,3.5)
rm(5,'bathroom',20.43,3.5,22.5,5.5); rm(5,'corridor',22.5,3.5,26.0,6.52)

W=[]
def w(x0,y0,x1,y1,t): W.append({'path':[[x0,y0],[x1,y1]],'thickness':t})
def poly(pts,t): W.append({'path':pts,'thickness':t})
D=0.15; I=0.08
# demising / perimeter
w(10.98,0.43,10.98,13.98,D)          # L|middle
w(1.6,7.3,10.98,7.3,D)               # unit3|unit6
w(28.6,6.52,28.6,13.98,D)            # corridor-R east
w(27.4,6.52,28.6,6.52,D)             # corridor-R south
w(27.4,7.94,27.4,13.98,D)            # corridor-R west (unit4)
w(28.6,10.4,36.85,10.4,D)            # unit1|unit0
w(10.98,6.52,17.94,6.52,D)           # SML north (stair south)
w(20.43,6.52,27.4,6.52,D)            # SMR north
w(10.98,7.94,27.4,7.94,D)            # N-whole south (stair north)
w(17.94,1.95,17.94,6.52,D); w(20.43,1.95,20.43,6.52,D); w(17.94,1.95,20.43,1.95,D)  # leg
w(27.4,0.43,27.4,6.52,D)             # SMR|unit1 (x27.4 south)
# balcony mouth walls + extensions through bumps
w(6.87,14.18,13.63,14.18,D); w(15.84,14.18,22.55,14.18,D); w(24.70,14.18,31.49,14.18,D)
w(1.4,2.17,1.4,4.75,D); w(37.05,2.20,37.05,4.77,D)
w(10.98,13.98,10.98,15.4,D); w(27.4,13.98,27.4,15.4,D); w(28.6,13.98,28.6,15.4,D)
# unit3 internal
w(5.5,0.43,5.5,7.3,I); w(1.6,4.2,5.5,4.2,I)
w(7.5,5.0,10.98,5.0,I); w(5.5,5.0,7.5,5.0,0.0)
w(7.5,5.0,7.5,7.3,I); w(9.5,5.0,9.5,7.3,I)
# unit6 internal
w(5.5,7.3,5.5,13.98,I); w(1.6,10.0,5.5,10.0,I)
w(7.5,9.3,10.98,9.3,I); w(5.5,9.3,7.5,9.3,0.0)
w(7.5,7.3,7.5,9.3,I); w(9.5,7.3,9.5,9.3,I)
# unit1 internal
w(27.4,4.0,31.5,4.0,I); w(31.5,3.5,36.85,3.5,I)
w(31.5,0.43,31.5,6.52,I); w(31.5,6.52,31.5,10.4,0.0)
w(33.0,3.5,33.0,6.52,I); w(28.6,5.0,31.5,5.0,I); w(28.6,4.0,28.6,6.52,I)
w(28.6,6.52,36.85,6.52,I)
# unit0 internal
w(33.0,10.4,33.0,13.98,0.0); w(35.3,10.4,35.3,13.98,I); w(35.3,12.4,36.85,12.4,I)
# unit4 internal
w(10.98,9.5,18.0,9.5,I); w(18.0,9.5,20.5,9.5,0.0); w(20.5,9.5,21.95,9.5,I)
w(14.5,9.5,14.5,13.98,I); w(18.0,9.5,18.0,13.98,I)
w(13.5,7.94,13.5,9.5,I); w(18.0,7.94,18.0,9.5,I); w(20.5,7.94,20.5,9.5,I)
w(21.95,9.5,21.95,13.98,I); w(23.27,9.68,23.27,13.98,I); w(27.0,9.68,27.0,13.98,I)
# elevator walls
w(21.95,8.07,21.95,9.68,I); w(23.27,8.07,23.27,9.68,I); w(21.95,9.68,23.27,9.68,I); w(21.95,8.07,23.27,8.07,I)
# unit2 internal
w(10.98,4.5,13.5,4.5,0.0); w(13.5,4.5,15.5,4.5,I); w(15.5,4.5,17.94,4.5,I); w(15.0,0.43,15.0,4.5,I)
w(13.5,4.0,13.5,6.52,I); w(15.5,4.0,15.5,6.52,I); w(13.5,4.0,15.5,4.0,I)
w(18.44,0.43,18.44,1.95,I); w(17.94,1.95,18.44,1.95,I)
# unit5 internal
w(20.43,3.5,26.0,3.5,I); w(24.0,0.43,24.0,3.5,0.0); w(22.5,3.5,22.5,6.52,I)
w(20.43,5.5,22.5,5.5,I); w(26.0,0.43,26.0,6.52,I)
# core rings (shafts) - closed loops
for t,p in CORES:
    if t=='staircase': continue
    poly(list(p.exterior.coords),0.12)
# extend open wall endpoints into facade / across junctions to close gaps
import math as _m
for ww in W:
    p=ww['path']
    if len(p)<2: continue
    if abs(p[0][0]-p[-1][0])<1e-6 and abs(p[0][1]-p[-1][1])<1e-6: continue
    for idx in (0,-1):
        a=p[idx]; b=p[1] if idx==0 else p[-2]
        dx=a[0]-b[0]; dy=a[1]-b[1]; L=_m.hypot(dx,dy)
        if L<1e-6: continue
        p[idx]=[a[0]+dx/L*0.2, a[1]+dy/L*0.2]
FAC=0.1

labels=[{'at':[(r[2]+r[4])/2,(r[3]+r[5])/2],'type':r[1],'unit':r[0]} for r in R]
labels+=[{'at':[28.0,11.0],'type':'corridor'}]
labels+=[
 {'at':[0.7,3.46],'type':'balcony','unit':3},
 {'at':[8.9,14.77],'type':'balcony','unit':6},
 {'at':[12.3,14.77],'type':'balcony','unit':4},
 {'at':[19.2,14.77],'type':'balcony','unit':4},
 {'at':[26.0,14.77],'type':'balcony','unit':4},
 {'at':[30.0,14.77],'type':'balcony','unit':0},
 {'at':[37.77,3.48],'type':'balcony','unit':1},
]
doors=[]
def door(x,y,wd,kind='room'): doors.append({'at':[x,y],'width':wd,'kind':kind})
door(10.98,6.9,0.95,'entrance'); door(10.98,7.6,0.95,'entrance')
door(28.0,6.52,0.95,'entrance'); door(28.6,12.0,0.95,'entrance')
door(17.5,7.94,0.95,'entrance'); door(16.5,6.52,0.95,'entrance'); door(24.0,6.52,0.95,'entrance')
# unit3
door(9.5,6.0,0.85); door(10.2,5.0,0.85); door(5.5,2.5,0.85); door(5.5,4.6,0.85)
# unit6
door(9.5,8.3,0.85); door(10.2,9.3,0.85); door(5.5,9.6,0.85); door(5.5,11.5,0.85)
# unit1
door(28.6,5.8,0.85); door(33.0,5.8,0.85); door(32.2,3.5,0.85); door(30.0,4.0,0.85); door(32.2,6.52,0.85); door(31.5,4.5,0.85)
# unit0
door(36.0,12.4,0.85)
# unit4
door(13.5,8.7,0.85); door(18.0,8.7,0.85); door(14.0,9.5,0.85); door(16.0,9.5,0.85); door(23.27,11.5,0.85); door(21.95,11.5,0.85); door(20.5,8.7,0.85)
# unit2
door(14.2,4.0,0.85); door(14.5,4.5,0.85); door(16.5,4.5,0.85)
# unit5
door(22.5,4.5,0.85); door(23.5,3.5,0.85)
# balcony
door(1.5,3.2,0.9); door(37.15,3.4,0.9)
door(8.9,14.1,0.9); door(12.3,14.1,0.9); door(19.2,14.1,0.9); door(26.0,14.1,0.9); door(30.0,14.1,0.9)

res,polys,cov=compute(W,labels,doors)
print('coverage',round(cov,4),'nspace',len(polys))
un=unit_net(res); tgt={0:27,1:87,2:45,3:65,4:82,5:27,6:65}
for u in range(7): print('unit',u,'net',round(un.get(u,0),1),'tgt',tgt[u])
for lab,p,a in res:
    if p is None: print('NOLABEL',lab)
def cw(path): return [to_orig(p) for p in path]
out={'facade':FAC,
 'walls':[{'path':cw(x['path']),'thickness':x['thickness']} for x in W],
 'labels':[{'at':to_orig(l['at']),'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in labels],
 'doors':[{'at':to_orig(d['at']),'width':d['width'],'kind':d['kind']} for d in doors]}
json.dump(out,open('layout.json','w'))
print('wrote', len(W),'walls')
