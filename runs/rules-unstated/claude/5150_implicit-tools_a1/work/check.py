import json
from geo import *
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
d=json.load(open('layout.json'))
out=Polygon(O)
inner=out.buffer(-d['facade'],join_style=2)
cp=[]
for C in cores:
    P=C['polygon']
    cp.append(Polygon(P['exterior'],P['holes']) if isinstance(P,dict) else Polygon(P))
core=unary_union(cp)
wl=[]
for wa in d['walls']:
    t=wa['thickness']
    if t>0: wl.append(LineString(wa['path']).buffer(t/2,cap_style=2,join_style=2))
    else: wl.append(LineString(wa['path']).buffer(0.005,cap_style=2))
walls=unary_union(wl)
free=inner.difference(walls).difference(core)
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
lab={}
from collections import defaultdict
ua=defaultdict(float)
for i,l in enumerate(d['labels']):
    pt=Point(l['at']); hit=[j for j,p in enumerate(polys) if p.contains(pt)]
    if len(hit)!=1: print('LABEL PROBLEM',l,hit)
    for j in hit: lab.setdefault(j,[]).append(l)
for j,p in enumerate(polys):
    if j not in lab: print('unlabeled',round(p.area,3),[round(c,2) for c in toL(p.representative_point().coords[0])]); continue
    l=lab[j]
    if len(l)>1: print('multi',l)
    l=l[0]; print(l.get('unit'),l['type'],round(p.area,1), 'L-at',[round(c,1) for c in toL(l['at'])])
    ua[l.get('unit')]+=p.area
print({k:round(v,1) for k,v in ua.items()})
lab_area=sum(p.area for j,p in enumerate(polys) if j in lab)
print('coverage', (lab_area+walls.intersection(out).union(core).area+ (out.area-inner.area))/out.area)
for dr in d['doors']:
    pt=Point(dr['at'])
    if not walls.contains(pt): print('door not in wall',dr,toL(dr['at']))
import math
# door span check
for dr in d['doors']:
    x,y=dr['at']
    # find wall containing
    best=None
    for wa in d['walls']:
        ls=LineString(wa['path'])
        if ls.distance(Point(x,y))<1e-3+wa['thickness']/2 and wa['thickness']>0:
            # segment direction
            for a,b in zip(wa['path'],wa['path'][1:]):
                sg=LineString([a,b])
                if sg.distance(Point(x,y))<wa['thickness']/2+1e-3: best=(a,b,wa['thickness'])
    if not best: print('no wall',dr); continue
    a,b,t=best; dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); dx/=n; dy/=n
    h=dr['width']/2
    for side in (1,-1):
        off=t/2+0.03
        seg=LineString([(x-dx*h-dy*off*side,y-dy*h+dx*off*side),(x+dx*h-dy*off*side,y+dy*h+dx*off*side)])
        if seg.intersects(walls) or not inner.contains(seg): print('door span blocked',dr,[round(c,2) for c in toL(dr['at'])],side)
