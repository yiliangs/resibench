import json,math,sys
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,polygonize
from geo import *
OL=Polygon([fwd(p) for p in O])
STP=Polygon([fwd(p) for p in ST['exterior']])
ELP=Polygon([fwd(p) for p in EL])
CORE=unary_union([STP,ELP])
def build(L):
    f=L['facade']
    interior=OL.buffer(-f,join_style=2)
    bands=[];zero=[]
    for w in L['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2,cap_style=3,join_style=2))
        else: zero.append(ls)
    free=interior.difference(unary_union(bands+[CORE]))
    # split by zero lines
    geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
    faces=[]
    for g in geoms:
        lines=[g.exterior]+list(g.interiors)+[z.intersection(g.buffer(0.001)) for z in zero]
        u=unary_union([g.boundary]+[z for z in zero])
        for p in polygonize(u):
            if p.representative_point().within(g) and p.area>1e-4: faces.append(p)
    res=[]
    used=set()
    for lb in L['labels']:
        pt=Point(lb['at'])
        hit=[i for i,fc in enumerate(faces) if fc.contains(pt)]
        if not hit: res.append((lb,None)); continue
        i=hit[0]
        if i in used: print('DUP label face',lb)
        used.add(i); res.append((lb,faces[i]))
    unl=[fc for i,fc in enumerate(faces) if i not in used and fc.area>0.05]
    return res,unl,faces
def report(L):
    res,unl,faces=build(L)
    tot={}
    for lb,fc in res:
        u=lb.get('unit','pub')
        if fc is None: print('LABEL MISSES',lb); continue
        b=fc.bounds
        w=min(b[2]-b[0],b[3]-b[1])
        print(f"{str(u):4} {lb['type']:10} {fc.area:6.2f}  bbox {b[0]:.2f},{b[1]:.2f}-{b[2]:.2f},{b[3]:.2f}  minw {w:.2f}")
        if lb['type']!='balcony': tot[u]=tot.get(u,0)+fc.area
    for u in sorted(tot,key=str): print('TOTAL',u,round(tot[u],2))
    for fc in unl: print('UNLABELED',round(fc.area,2),fc.representative_point())
