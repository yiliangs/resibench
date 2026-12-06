import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from conv import OUT, COREU, CORES, compute, unit_net, to_orig, FAC

R=[]  # (unit,type,x0,y0,x1,y1)
def rm(u,t,x0,y0,x1,y1):
    if x1-x0>0.01 and y1-y0>0.01: R.append((u,t,x0,y0,x1,y1))

# UNIT3 (3.5) L-bottom x[1.6,10.98]y[0.43,7.3]
rm(3,'bedroom',1.6,0.43,5.5,4.2)
rm(3,'bedroom',1.6,4.2,5.5,7.3)
rm(3,'living',5.5,0.43,10.98,5.0)
rm(3,'kitchen',5.5,5.0,7.5,7.3)
rm(3,'bathroom',7.5,5.0,9.5,7.3)
rm(3,'corridor',9.5,5.0,10.98,7.3)
# UNIT6 (3.5) L-top x[1.6,10.98]y[7.3,13.98]
rm(6,'bedroom',1.6,7.3,5.5,10.0)
rm(6,'bedroom',1.6,10.0,5.5,13.98)
rm(6,'living',5.5,9.3,10.98,13.98)
rm(6,'kitchen',5.5,7.3,7.5,9.3)
rm(6,'bathroom',7.5,7.3,9.5,9.3)
rm(6,'corridor',9.5,7.3,10.98,9.3)
# UNIT1 (4.5) R-bottom x[27.4,36.85]y[0.43,6.52] + x[28.6,36.85]y[6.52,10.4]
rm(1,'bedroom',27.4,0.43,31.5,4.0)
rm(1,'bedroom',31.5,0.43,36.85,3.5)
rm(1,'bedroom',33.0,3.5,36.85,6.52)
rm(1,'living',31.5,6.52,36.85,10.4)
rm(1,'kitchen',28.6,6.52,31.5,10.4)
rm(1,'bathroom',28.6,5.0,31.5,6.52)
rm(1,'bathroom',31.5,3.5,33.0,5.0)
rm(1,'corridor',27.4,4.0,28.6,6.52)
rm(1,'corridor',28.6,4.0,31.5,5.0)
rm(1,'corridor',31.5,5.0,33.0,6.52)
# UNIT0 (1.5) R-top x[28.6,36.85]y[10.4,13.98]
rm(0,'living',28.6,10.4,33.5,13.98)
rm(0,'kitchen',33.5,10.4,35.3,13.98)
rm(0,'bathroom',35.3,10.4,36.85,12.4)
rm(0,'corridor',35.3,12.4,36.85,13.98)
# UNIT4 (4.5) N-whole x[10.98,27.4]y[7.94,13.98] minus elevator
rm(4,'bedroom',10.98,9.5,14.5,13.98)
rm(4,'bedroom',14.5,9.5,18.0,13.98)
rm(4,'bedroom',23.27,9.68,27.4,13.98)
rm(4,'living',18.0,9.5,21.95,13.98)
rm(4,'kitchen',18.0,7.94,20.5,9.5)
rm(4,'bathroom',10.98,7.94,13.5,9.5)
rm(4,'bathroom',20.5,7.94,21.95,9.5)
rm(4,'corridor',13.5,7.94,18.0,9.5)
rm(4,'corridor',21.95,9.68,23.27,13.98)
# UNIT2 (2.5) SML x[10.98,17.94]y[0.43,6.52]
rm(2,'living',10.98,0.43,15.0,4.0)
rm(2,'bedroom',15.0,0.43,17.94,4.0)
rm(2,'kitchen',10.98,4.0,13.5,6.52)
rm(2,'bathroom',13.5,4.0,15.5,5.0)
rm(2,'corridor',13.5,5.0,17.94,6.52)
rm(2,'corridor',15.5,4.0,17.94,5.0)
# UNIT5 (1.5) SMR x[20.43,27.4]y[0.43,6.52]
rm(5,'living',20.43,0.43,25.0,4.0)
rm(5,'kitchen',25.0,0.43,27.4,4.0)
rm(5,'bathroom',20.43,4.0,22.5,6.52)
rm(5,'corridor',22.5,4.0,27.4,6.52)
# PUBLIC corridor-R x[27.4,28.6]y[6.52,13.98]
PUB=[]

# ---- auto walls from room adjacency ----
EPS=0.02
def overlap(a0,a1,b0,b1):
    lo=max(a0,b0); hi=min(a1,b1)
    return (lo,hi) if hi-lo>EPS else None
W=[]
open_edges=set()  # (orient,coord,lo,hi) marked open
def mark_open(orient,coord,lo,hi): open_edges.add((orient,round(coord,2),round(lo,2),round(hi,2)))
# kitchen open to living edges:
mark_open('h',5.0,5.5,7.5)     # unit3
mark_open('h',9.3,5.5,7.5)     # unit6
mark_open('v',31.5,6.52,10.4)  # unit1
mark_open('v',33.5,10.4,13.98) # unit0
mark_open('h',9.5,18.0,20.5)   # unit4
mark_open('h',4.0,10.98,13.5)  # unit2
mark_open('v',25.0,0.43,4.0)   # unit5
def is_open(orient,coord,lo,hi):
    for (o,c,a,b) in open_edges:
        if o==orient and abs(c-coord)<EPS and a-EPS<=lo and hi<=b+EPS: return True
    return False
seen=set()
n=len(R)
for i in range(n):
    u,t,x0,y0,x1,y1=R[i]
    for j in range(n):
        if i==j: continue
        u2,t2,a0,b0,a1,b1=R[j]
        # vertical shared: i.right == j.left
        if abs(x1-a0)<EPS:
            ov=overlap(y0,y1,b0,b1)
            if ov:
                key=('v',round(x1,2),round(ov[0],2),round(ov[1],2))
                if key in seen: continue
                seen.add(key)
                th=0.0 if is_open('v',x1,*ov) else (0.2 if u!=u2 else (0.0 if (t==t2=='corridor') else 0.1))
                W.append({'path':[[x1,ov[0]],[x1,ov[1]]],'thickness':th})
        # horizontal shared: i.top == j.bottom
        if abs(y1-b0)<EPS:
            ov=overlap(x0,x1,a0,a1)
            if ov:
                key=('h',round(y1,2),round(ov[0],2),round(ov[1],2))
                if key in seen: continue
                seen.add(key)
                th=0.0 if is_open('h',y1,*ov) else (0.2 if u!=u2 else (0.0 if (t==t2=='corridor') else 0.1))
                W.append({'path':[[ov[0],y1],[ov[1],y1]],'thickness':th})
# public corridor-R x[27.4,28.6]y[6.52,13.98]
W.append({'path':[[28.6,6.52],[28.6,13.98]],'thickness':0.2})  # east to unit1/unit0
W.append({'path':[[27.4,6.52],[28.6,6.52]],'thickness':0.2})   # south to unit1
W.append({'path':[[27.4,7.94],[27.4,13.98]],'thickness':0.2})  # west to unit4 (y6.52-7.94 open to stair)
W.append({'path':[[28.6,13.98],[28.6,15.4]],'thickness':0.2})  # through bump C
# demising L split (unit3|unit6) at y7.3
W.append({'path':[[1.6,7.3],[10.98,7.3]],'thickness':0.2})
# L | middle demising x10.98
W.append({'path':[[10.98,0.43],[10.98,13.98]],'thickness':0.2})
W.append({'path':[[10.98,13.98],[10.98,15.4]],'thickness':0.2})
# extend north demising walls through balcony bumps
W.append({'path':[[21.95,13.98],[21.95,15.4]],'thickness':0.2})
W.append({'path':[[27.4,13.98],[27.4,15.4]],'thickness':0.2})
# balcony mouth walls (separate bumps from rooms)
W.append({'path':[[6.87,14.18],[13.63,14.18]],'thickness':0.2})   # bump A
W.append({'path':[[15.84,14.18],[22.55,14.18]],'thickness':0.2})  # bump B
W.append({'path':[[24.70,14.18],[31.49,14.18]],'thickness':0.2})  # bump C
W.append({'path':[[1.4,2.17],[1.4,4.75]],'thickness':0.2})        # left bump
W.append({'path':[[37.05,2.20],[37.05,4.77]],'thickness':0.2})    # right bump
# core ring walls
for t,p in CORES:
    ring=list(p.exterior.coords)
    W.append({'path':ring,'thickness':0.15})
# extend open wall endpoints to close junction gaps (skip closed rings)
import math as _m
def _extend(w):
    p=w['path']
    if len(p)<2: return
    if abs(p[0][0]-p[-1][0])<1e-6 and abs(p[0][1]-p[-1][1])<1e-6: return
    for idx,dir in ((0,-1),(-1,1)):
        a=p[idx]; b=p[1] if idx==0 else p[-2]
        dx=a[0]-b[0]; dy=a[1]-b[1]; L=_m.hypot(dx,dy)
        if L<1e-6: continue
        p[idx]=[a[0]+dir*dx/L*0.15, a[1]+dir*dy/L*0.15]
for w in W: _extend(w)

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
# entrances
door(10.98,6.9,0.95,'entrance')  # unit3 -> stair west
door(10.98,7.6,0.95,'entrance')  # unit6 -> stair west
door(28.0,6.52,0.95,'entrance')  # unit1 -> corridor-R
door(28.6,12.0,0.95,'entrance')  # unit0 -> corridor-R
door(17.5,7.94,0.95,'entrance')  # unit4 -> stair north
door(16.5,6.52,0.95,'entrance')  # unit2 -> stair south
door(24.0,6.52,0.95,'entrance')  # unit5 -> stair south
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
door(14.5,4.0,0.85); door(14.5,5.0,0.85); door(16.5,4.0,0.85)
# unit5
door(22.5,5.0,0.85); door(23.5,4.0,0.85); door(26.0,4.0,0.85)
# balcony doors
door(1.5,3.2,0.9); door(37.15,3.4,0.9)
door(8.9,14.1,0.9); door(12.3,14.1,0.9); door(19.2,14.1,0.9)
door(26.0,14.1,0.9); door(30.0,14.1,0.9)
res,polys,cov=compute(W,labels,doors)
print('coverage',round(cov,4),'nspace',len(polys))
un=unit_net(res)
tgt={0:27,1:87,2:45,3:65,4:82,5:27,6:65}
for u in range(7):
    print('unit',u,'net',round(un.get(u,0),1),'target',tgt[u],'min',round(tgt[u]*0.9,1),'max',round(tgt[u]*1.1,1))
for lab,p,a in res:
    if p is None: print('NOLABEL',lab)
json.dump({'W':W,'labels':labels,'R':R},open('draft.json','w'))
# ---- output layout.json in original coords ----
def cw(path): return [to_orig(p) for p in path]
out={'facade':FAC,
 'walls':[{'path':cw(w['path']),'thickness':w['thickness']} for w in W],
 'labels':[{'at':to_orig(l['at']),'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in labels],
 'doors':[{'at':to_orig(d['at']),'width':d['width'],'kind':d['kind']} for d in doors]}
json.dump(out,open('layout.json','w'))
print('wrote layout.json', len(W),'walls',len(labels),'labels',len(doors),'doors')
