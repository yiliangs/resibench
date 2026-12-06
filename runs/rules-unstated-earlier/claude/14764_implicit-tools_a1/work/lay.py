import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from shapely import affinity
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=-math.degrees(math.atan2(-0.4,5.53))
R=lambda g,a=ang: affinity.rotate(g,a,origin=(0,0))
O=R(Polygon(d['outline']))
cores=[R(Polygon(c['polygon'])) for c in d['cores']]
F=0.3
D=0.25; P=0.1
S,N=2.2,12.4   # facade centrelines
W=[]
def w(pts,t): W.append((pts,t))
# public corridor / demising
w([(9.35,13.3),(9.35,7.3)],D)
w([(13.7,7.3),(13.7,13.6)],D)
w([(9.35,9.5),(13.7,9.5)],D)
w([(11.33,9.5),(11.33,9.08),(11.97,9.08),(11.97,9.5)],P)
YC=5.0  # loggia north wall
w([(11.5,S),(11.5,YC)],D)
w([(9.35,7.3),(9.35,YC),(8.8,YC),(8.8,S)],D)  # west unit kitchen to loggia/store
w([(13.7,7.3),(13.7,YC),(14.8,YC),(14.8,S)],D)
w([(9.35,YC),(13.7,YC)],D)
# west unit
YH=7.1; YB=8.3
w([(-0.3,YH),(9.35,YH)],P)
w([(2.0,YB),(7.0,YB)],P)   # bedrooms south wall
w([(-0.3,YB),(2.0,YB)],P)
w([(3.9,YB),(3.9,N)],P)
w([(7.0,YB),(7.0,N)],P)
w([(7.0,9.9),(9.35,9.9)],P)
w([(2.0,YH),(2.0,YB)],P)
w([(6.0,S),(6.0,YH)],0)
# east unit
w([(13.7,9.9),(16.0,9.9)],P)
w([(16.0,YB),(16.0,N)],P)
w([(13.7,YH),(23.3,YH)],P)
w([(16.0,YB),(23.3,YB)],P)
w([(19.3,YB),(19.3,N)],P)
w([(21.2,YH),(21.2,YB)],P)
w([(17.0,S),(17.0,YH)],0)
L=[((10.4,8.4),'corridor',None),
 ((10.2,3.6),'balcony',0),
 ((13.1,3.6),'balcony',1),
 ((2,10),'bedroom',0),((5.5,10),'bedroom',0),((8.2,11),'bathroom',0),((8.2,8.8),'corridor',0),
 ((3,4.5),'living',0),((7.6,4.5),'kitchen',0),((1.0,7.7),'storeroom',0),
 ((14.8,11),'bathroom',1),((14.8,8.8),'corridor',1),((17.6,10.5),'bedroom',1),((20.8,10.5),'bedroom',1),
 ((16.0,4.5),'kitchen',1),((19.5,4.5),'living',1),((22,7.7),'storeroom',1)]
DR=[((9.35,8.4),1.0,'entrance'),((13.7,8.4),1.0,'entrance'),((10.3,9.5),1.1,'room'),
 ((8.2,9.9),0.8,'room'),((3.0,YB),0.8,'room'),((6.4,YB),0.8,'room'),((4.5,YH),0.9,'room'),
 ((8.8,3.6),0.9,'room'),((2.0,7.7),0.7,'room'),
 ((14.8,9.9),0.8,'room'),((17.0,YB),0.8,'room'),((20.0,YB),0.8,'room'),((18.5,YH),0.9,'room'),
 ((14.8,3.6),0.9,'room'),((21.2,7.7),0.7,'room')]
# simulate
band=O.difference(O.buffer(-F,join_style=2))
wallg=unary_union([LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in W if t>0]+[band]+cores)
zero=unary_union([LineString(p) for p,t in W if t==0]).buffer(0.001,cap_style=2)
free=O.difference(wallg).difference(zero)
parts=list(getattr(free,'geoms',[free]))
area={}
for pt,ty,u in L:
    hit=[g for g in parts if g.contains(Point(pt))]
    a=hit[0].area if hit else None
    print(ty,u,pt,round(a,2) if a else 'NONE')
    if a: area[u]=area.get(u,0)+(0 if ty=='balcony' else a)
print({k:round(v,1) for k,v in area.items()})
lab=[g for g in parts if any(g.contains(Point(p)) for p,_,_ in L)]
for g in parts:
    if g not in lab and g.area>0.05: print('unlabelled',round(g.area,2),g.representative_point())
r2=lambda x,y: [round(v,2) for v in R(Point(x,y),-ang).coords[0]]
out={"facade":F,"walls":[{"path":[r2(*p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict(at=r2(*p),type=ty,**({"unit":u} if u is not None else {})) for p,ty,u in L],
 "doors":[{"at":r2(*p),"width":wd,"kind":k} for p,wd,k in DR]}
json.dump(out,open('layout.json','w'))
import sys; sys.exit()
fig,ax=plt.subplots(figsize=(16,9))
for g in parts:
    ax.fill(*g.exterior.xy,alpha=.4)
for c in cores: ax.fill(*c.exterior.xy,color='k')
ax.plot(*O.exterior.xy,'k')
for p,ty,u in L: ax.text(p[0],p[1],f'{ty}{u if u is not None else ""}',fontsize=7)
for p,wd,k in DR: ax.plot(*p,'ro')
ax.set_aspect('equal'); plt.savefig('p.png',dpi=70)
