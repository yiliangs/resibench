import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import O,S,G,L
F=0.3
D=0.25; I=0.1
W=[]  # local walls
def w(pts,t): W.append((pts,t))
# A/B and corridor
w([[5.55,0.7],[15.455,0.7]],D)          # A south (A|B, A|corr)
w([[15.455,0.7],[15.455,6.4]],D)        # A east vs core
w([[15.73,1.73],[15.73,6.4]],0.3)       # filler to core
w([[13.2,0.7],[13.2,-0.95]],D)           # corridor west end
w([[13.2,-0.95],[18.575,-0.95]],D)        # corridor south
w([[18.575,-4.3],[18.575,6.4]],D)       # C west demising
# unit A interior
w([[11.0,0.7],[11.0,2.6]],I)
w([[8.4,0.7],[8.4,2.6]],I)
w([[8.4,2.6],[15.455,2.6]],I)
w([[5.55,2.6],[8.4,2.6]],0)
w([[12.0,2.6],[12.0,6.4]],I)
# unit B interior
w([[5.55,-0.95],[9.5,-0.95]],0)
w([[9.5,-0.95],[13.2,-0.95]],I)
w([[9.5,-0.95],[9.5,0.7]],I)
w([[12.2,-4.3],[12.2,-0.8]],I) if False else None
w([[12.2,-5.47],[12.2,-0.95]],I)
w([[12.2,-2.3],[15.0,-2.3]],I)
w([[15.0,-4.3],[15.0,-0.95]],I)
# unit C interior
w([[18.575,-1.4],[25.55,-1.4]],I)
w([[20.6,-4.3],[20.6,-1.4]],I)
w([[21.6,-1.4],[21.6,6.4]],I)
w([[18.575,2.4],[21.6,2.4]],I)
w([[21.6,0.4],[25.55,0.4]],0)
w([[18.575,1.3],[19.9,1.3]],I)
w([[19.9,1.3],[19.9,2.4]],I)
lab=[([3+5,4.5],'living',0),([7.0,1.6],'kitchen',0),([9.8,1.6],'bathroom',0),([13,1.6],'corridor',0),([13.7,4.5],'bedroom',0),
 ([8,-2.5],'living',1),([7.5,0],'kitchen',1),([11.3,0],'storeroom',1),([13.5,-1.6],'corridor',1),([13.5,-3.3],'bathroom',1),([16.7,-2.5],'bedroom',1),
 ([16.5,0],'corridor',None),
 ([20.1,4.3],'bedroom',2),([20.5,0.5],'corridor',2),([19.2,1.85],'storeroom',2),([19.8,-2.8],'bathroom',2),([23.2,-2.8],'bedroom',2),([23.5,-0.5],'kitchen',2),([23.5,3.5],'living',2)]
doors=[([14.4,0.7],1.0,'entrance'),([13.9,-0.95],1.0,'entrance'),([18.575,0.0],1.0,'entrance'),
 ([11.0,1.6],0.8,'room'),([11.5,2.6],0.8,'room'),([13.0,2.6],0.8,'room'),
 ([12.2,-1.6],0.9,'room'),([13.6,-2.3],0.8,'room'),([15.0,-1.65],0.8,'room'),([12.7,-0.95],0.8,'room'),
 ([19.6,-1.4],0.8,'room'),([21.1,-1.4],0.8,'room'),([20.75,2.4],0.8,'room'),([21.6,1.3],0.9,'room'),([19.2,1.3],0.7,'room')]
out={"facade":F,"walls":[{"path":[G(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict(at=G(p),type=ty,**({} if u is None else {"unit":u})) for p,ty,u in lab],
 "doors":[{"at":G(p),"width":wd,"kind":k} for p,wd,k in doors]}
json.dump(out,open('layout.json','w'))
# check
ol=Polygon(O); inner=ol.buffer(-F,join_style=2)
core=Polygon(S)
wp=[LineString(p['path']).buffer(p['thickness']/2,cap_style=2,join_style=2) for p in out['walls'] if p['thickness']>0]
free=inner.difference(unary_union(wp+[core]+[LineString(p['path']).buffer(0.0005,cap_style=2) for p in out['walls'] if p['thickness']==0]))
zero=unary_union([LineString(p['path']) for p in out['walls'] if p['thickness']==0])
from shapely.ops import split, polygonize
import shapely
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
# split by zero walls
pieces=[]
for pg in parts:
    pieces.append(pg)
tot={}
used=set()
for l in out['labels']:
    pt=Point(l['at'])
    hit=[i for i,q in enumerate(pieces) if q.contains(pt)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]; used.add(i); a=pieces[i].area
    print(l['type'],l.get('unit'),round(a,2))
    tot[l.get('unit')]=tot.get(l.get('unit'),0)+a
print({k:round(v,1) for k,v in tot.items()})
for i,q in enumerate(pieces):
    if i not in used and q.area>0.05: print('unused',round(q.area,2),[L(c) for c in list(q.exterior.coords)[:3]])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(12,12))
ax.fill(*inner.exterior.xy,color='#eee')
for q in pieces: ax.fill(*q.exterior.xy,alpha=.4)
for g in wp: ax.fill(*g.exterior.xy,color='k')
ax.plot(*ol.exterior.xy,'k'); ax.fill(*core.exterior.xy,color='r',alpha=.5)
for l in out['labels']: ax.text(*l['at'],l['type'][:4]+str(l.get('unit','')),fontsize=8)
for d in out['doors']: ax.plot(*d['at'],'go' if d['kind']=='room' else 'bs')
ax.set_aspect('equal'); fig.savefig('plan.png',dpi=70)
