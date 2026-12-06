from frame import *
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import json
F=0.3
outl=Polygon(O)
outl_loc=Polygon([tl(p) for p in O])
TOP=9   # sentinel: extend to facade
def clipend(a,b):
    # a inner point, b sentinel beyond facade: find boundary intersection along a->b, back off 0.15
    ray=LineString([a,b])
    inter=ray.intersection(outl_loc.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    pb=Point(b)
    p=min(pts,key=lambda q:pb.distance(q))
    dx,dy=a[0]-b[0],a[1]-b[1]; L=math.hypot(dx,dy)
    return (p.x+dx/L*0.15,p.y+dy/L*0.15)
D=0.25; I=0.12
W=[]
def wall(pts,t,s0=False,s1=False):
    pts=list(pts)
    o=list(pts)
    if s0: pts[0]=clipend(o[1],o[0])
    if s1: pts[-1]=clipend(o[-2],o[-1])
    W.append((pts,t))
UW,UE=7.52,10.14
# stair/corridor/demising
wall([(UW,2),(UW,-15)],D,True,True)
wall([(UE,2),(UE,-15)],D,True,True)
wall([(UW,-6.9),(UE,-6.9)],D)
# west unit
wall([(UW,-8.2),(UE,-8.2)],0.2)
wall([(3.9,2),(3.9,-8.0)],I,True)
wall([(-2,-4.2),(3.9,-4.2)],I,True)
wall([(-2,-8.0),(3.9,-8.0)],I,True)
wall([(3.9,-2.6),(UW,-2.6)],I)
wall([(6.3,2),(6.3,-2.6)],I,True)
wall([(3.9,-6.0),(UW,-6.0)],0)
wall([(3.9,-8.0),(UW,-8.0)],0)
# east unit
wall([(13.0,2),(13.0,-7.2)],I,True)
wall([(UE,-2.6),(13.0,-2.6)],I)
wall([(11.4,-2.6),(11.4,-4.3)],I)
wall([(UE,-4.3),(11.4,-4.3)],I)
wall([(13.0,-4.0),(20,-4.0)],I,False,True)
wall([(UE,-7.2),(13.0,-7.2)],I)
wall([(13.0,-7.2),(20,-7.2)],0,False,True)
wall([(14.4,-9.0),(14.4,-15)],D,False,True)
wall([(14.4,-9.0),(20,-9.0)],D,False,True)
labels=[((2,-2),'bedroom',0),((2,-6),'bedroom',0),((5.1,-1.3),'bathroom',0),((6.9,-1.3),'storeroom',0),
 ((5.5,-4.5),'corridor',0),((5.5,-7.0),'kitchen',0),((3.5,-10),'living',0),((8.8,-9.8),'balcony',0),((8.8,-7.6),'storeroom',0),
 ((8.8,-5.9),'corridor',None),
 ((11.6,-1.3),'bathroom',1),((10.8,-3.5),'storeroom',1),((12,-5.5),'corridor',1),((15.3,-2),'bedroom',1),
 ((15.3,-5.6),'kitchen',1),((12,-9.5),'living',1),((16,-10.6),'balcony',1)]
doors=[((UW,-5.4),1.0,'entrance'),((UE,-5.9),1.0,'entrance'),
 ((3.9,-3.3),0.8,'room'),((3.9,-5.1),0.8,'room'),((5.1,-2.6),0.8,'room'),((6.9,-2.6),0.7,'room'),((UW,-10.0),0.9,'room'),((UW,-7.55),0.7,'room'),
 ((11.4,-3.45),0.7,'room'),((11.7,-2.6),0.8,'room'),((13.0,-3.3),0.8,'room'),((13.0,-5.6),0.8,'room'),((11.6,-7.2),0.9,'room'),((14.4,-10.5),0.9,'room')]
out={"facade":F,
 "walls":[{"path":[list(tw(p)) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict({"at":list(tw(p)),"type":ty},**({"unit":u} if u is not None else {})) for p,ty,u in labels],
 "doors":[{"at":list(tw(p)),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('layout.json','w'))
# check
inner=outl.buffer(-F,join_style=2)
wb=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) if w['thickness']>0 else LineString(w['path']).buffer(0.001,cap_style=2) for w in out['walls']])
core=Polygon(ST)
free=inner.difference(wb).difference(core)
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tot={}
for l in out['labels']:
    p=Point(l['at']); c=[g for g in comps if g.contains(p)]
    a=c[0].area if c else None
    print(l['type'],l.get('unit'),round(a,2) if a else 'NONE')
    if l['type']!='balcony' and 'unit' in l: tot[l['unit']]=tot.get(l['unit'],0)+a
print(tot)
lab=[Point(l['at']) for l in out['labels']]
for g in comps:
    if not any(g.contains(p) for p in lab) and g.area>0.05: print('unlabelled',round(g.area,2),g.representative_point())
def lab_of(pt):
    for l in out['labels']:
        for g in comps:
            if g.contains(Point(l['at'])) and g.distance(pt)<0.01: return l['type']+str(l.get('unit',''))
    return '-'
for d in out['doors']:
    p=Point(d['at'])
    w=min(out['walls'],key=lambda w:LineString(w['path']).distance(p))
    (x1,y1),(x2,y2)=w['path'][0],w['path'][-1]; L=math.hypot(x2-x1,y2-y1); nx,ny=-(y2-y1)/L,(x2-x1)/L
    a=Point(p.x+nx*0.25,p.y+ny*0.25); b=Point(p.x-nx*0.25,p.y-ny*0.25)
    print(d['kind'],lab_of(a),'<->',lab_of(b), round(LineString(w['path']).distance(p),3))
cor=[g for g in comps if g.contains(Point(out['labels'][9]['at']))][0]
print('corr-core dist',cor.distance(core))
