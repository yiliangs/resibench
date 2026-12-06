import json,math,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D=json.load(open('/home/agent/work/tools/input.json'))
a=math.atan2(2.14,12.69); c,s=math.cos(a),math.sin(a); O=(0,2.14)
def G(p): u,v=p; return [round(c*u+s*v+O[0],2), round(-s*u+c*v+O[1],2)]
F=0.45
W=[]  # (path,t)
def w(t,*pts): W.append(([list(p) for p in pts],t))
# south/demising
w(0.25,(0.2,6.07),(10.5,6.07))
w(0.25,(0.2,7.95),(4.57,7.95))
w(0.25,(4.57,6.07),(4.57,9.805))
w(0.25,(4.57,9.805),(8.0,9.805))
w(0.25,(8.0,7.3),(8.0,9.805))
w(0.25,(8.0,7.3),(10.3,7.3))
w(0.12,(8.0,9.805),(10.2,9.805),(10.2,8.5))
w(0.12,(9.6,9.805),(9.6,11.2))
w(0.12,(0.2,11.2),(9.6,11.2))
w(0.12,(4.57,9.805),(4.57,11.2))
w(0.12,(5.6,11.2),(5.6,14.7))
w(0,(9.6,11.2),(12.6,11.2))
w(0.12,(0.2,4.6),(7.95,4.6))
w(0.12,(3.45,0.2),(3.45,4.6))
w(0.3,(6.435,0.2),(6.435,4.6))
w(0.12,(2.5,4.6),(2.5,6.07))
w(0.12,(7.95,4.6),(7.95,6.07))
w(0,(9.6,3.5),(12.6,3.5))
w(0,(9.6,3.5),(9.6,6.07))
L=[((1.9,2.5),'bedroom',0),((4.9,2.5),'bedroom',0),((1.4,5.3),'storeroom',0),((5.0,5.3),'corridor',0),
   ((2.5,7.0),'bathroom',0),((8.5,2.5),'living',0),((11.0,4.6),'kitchen',0),
   ((7.0,8.0),'corridor',None),
   ((2.5,9.5),'bedroom',1),((3,12.8),'bedroom',1),((7,10.5),'corridor',1),((9.0,8.5),'bathroom',1),
   ((11.0,10.3),'kitchen',1),((9,12.8),'living',1)]
Dr=[((7.1,6.07),1.0,'entrance'),((7.0,9.805),1.0,'entrance'),
    ((2.97,4.6),0.8,'room'),((5.5,4.6),0.8,'room'),((2.5,5.3),0.7,'room'),((3.7,6.07),0.8,'room'),((7.95,5.3),0.9,'room'),
    ((4.57,10.5),0.8,'room'),((5.1,11.2),0.8,'room'),((7.6,11.2),0.9,'room'),((9.0,9.805),0.8,'room')]
out={"facade":F,"walls":[{"path":[G(p) for p in pth],"thickness":t} for pth,t in W],
 "labels":[dict({"at":G(p),"type":ty},**({} if u is None else {"unit":u})) for p,ty,u in L],
 "doors":[{"at":G(p),"width":wd,"kind":k} for p,wd,k in Dr]}
json.dump(out,open('/home/agent/work/layout.json','w'))
# ---- check in global
outl=Polygon(D['outline'])
for join in ('mitre','round'):
  inner=outl.buffer(-F,join_style=join)
  cores=[Polygon(cc['polygon']) for cc in D['cores']]
  wp=[]
  for wl in out['walls']:
    t=wl['thickness']; 
    ls=LineString(wl['path'])
    wp.append(ls.buffer(max(t,0.002)/2,cap_style='flat',join_style='mitre'))
  free=inner.difference(unary_union(wp+cores))
  polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
  print(join,'pieces',len(polys))
  tot={}
  for pg in polys:
    labs=[l for l in out['labels'] if pg.contains(Point(l['at']))]
    if len(labs)!=1: print('  piece area %.2f labels %s at %s'%(pg.area,[l['type'] for l in labs],pg.representative_point()))
    for l in labs:
      u=l.get('unit','pub'); tot[u]=tot.get(u,0)+pg.area
      if join=='mitre': print('  %s %s %.2f'%(u,l['type'],pg.area))
  print(join,{k:round(v,2) for k,v in tot.items()})
# plot local
fig,ax=plt.subplots(figsize=(10,12))
def Lc(p):
    x,y=p[0]-O[0],p[1]-O[1]; return (c*x-s*y, s*x+c*y)
inner=outl.buffer(-F,join_style='mitre')
for g in [outl,inner]+cores: ax.plot(*zip(*[Lc(p) for p in g.exterior.coords]),'k-',lw=0.8)
for pg in wp:
  for g in (pg.geoms if pg.geom_type=='MultiPolygon' else [pg]):
    ax.fill(*zip(*[Lc(p) for p in g.exterior.coords]),color='gray')
for l in out['labels']: ax.text(*Lc(l['at']),l['type'][:4]+str(l.get('unit','')),fontsize=8,ha='center')
for d in out['doors']: ax.plot(*Lc(d['at']),'ro')
ax.set_aspect('equal'); ax.grid(True); plt.savefig('/home/agent/work/tools/plan.png',dpi=70)
