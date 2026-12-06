import json,math,sys
from shapely.geometry import Polygon,box,LineString,Point
from shapely.ops import unary_union,polygonize
from plan import *
def tor(p):  # rotated->original
    u,v=p; return (round(c*u+s*v,2), round(-s*u+c*v,2))
# check rotation inverse
walls=[]
names=list(R_)
segs=[]
for i in range(len(names)):
  for j in range(i+1,len(names)):
    a,b=names[i],names[j]
    ua,ub=R_[a][0],R_[b][0]
    if frozenset((a,b)) in OPEN: t=0
    elif ua==ub: t=0.1
    else: t=0.2
    for ra in R_[a][2]:
      for rb in R_[b][2]:
        ia=box(ra[0],ra[2],ra[1],ra[3]).boundary.intersection(box(rb[0],rb[2],rb[1],rb[3]).boundary)
        for g in getattr(ia,'geoms',[ia]):
          if g.geom_type=='LineString' and g.length>1e-6:
            segs.append((list(g.coords),t,a,b))
# overlap check
for a in names:
  for b in names:
    if a<b:
      for ra in R_[a][2]:
        for rb in R_[b][2]:
          if box(ra[0],ra[2],ra[1],ra[3]).intersection(box(rb[0],rb[2],rb[1],rb[3])).area>1e-6: print('OVERLAP',a,b)
out={'facade':0.3,'walls':[],'labels':[],'doors':[]}
for co,t,a,b in segs:
  out['walls'].append({'path':[list(tor(p)) for p in co],'thickness':t})
for path,t in CORE_WALLS:
  out['walls'].append({'path':[list(tor(p)) for p in path],'thickness':t})
LAB={}
for n,(un,typ,rects) in R_.items():
  # label: centre of largest rect
  r=max(rects,key=lambda r:(r[1]-r[0])*(r[3]-r[2]))
  LAB[n]=((r[0]+r[1])/2,(r[2]+r[3])/2)
  out['labels'].append({'at':list(tor(LAB[n])),'type':typ,**({'unit':UNITIDX[un]} if UNITIDX[un] is not None else {})})
for u,v,w,k in DOORS:
  out['doors'].append({'at':list(tor((u,v))),'width':w,'kind':k})
json.dump(out,open('layout.json','w'))
print(len(out['walls']),'walls')
