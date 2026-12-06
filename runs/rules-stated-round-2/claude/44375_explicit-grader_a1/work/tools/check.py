import sys,json
sys.path.insert(0,'/home/agent/work/tools')
from frame import *
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
O=Polygon(d['outline'])
cores=[]
for c in d['cores']:
    P=c['polygon']
    if isinstance(P,dict): cores.append(Polygon(P['exterior'],P['holes']))
    else: cores.append(Polygon(P))
C=unary_union(cores)
band=O.difference(O.buffer(-lay['facade'],join_style=2))
ws=[]
for wl in lay['walls']:
    if wl['thickness']>0: ws.append(LineString(wl['path']).buffer(wl['thickness']/2,cap_style=2,join_style=2))
    else: ws.append(LineString(wl['path']).buffer(0.005,cap_style=2,join_style=2))
WU=unary_union(ws)
free=O.difference(band).difference(C).difference(WU)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
units={}
used=0
for p in sorted(polys,key=lambda p:-p.area):
    labs=[l for l in lay['labels'] if p.contains(Point(l['at']))]
    if not labs:
        if p.area>0.05: print('UNLABELED %.2f at %s'%(p.area,[round(v,1) for v in tolocal(p.representative_point().coords[0])]))
        continue
    if len(labs)>1: print('MULTI',labs)
    l=labs[0]; used+=p.area
    r=p.minimum_rotated_rectangle; xs=r.exterior.coords
    import math
    a=math.dist(xs[0],xs[1]); b=math.dist(xs[1],xs[2])
    s,lg=min(a,b),max(a,b)
    u=l.get('unit','P')
    units.setdefault(u,[]).append((l['type'],round(p.area,2),round(s,2),round(lg,2)))
for u in sorted(units,key=str):
    tot=sum(a for t,a,s,l in units[u] if t!='balcony')
    print('UNIT',u,'net %.1f'%tot)
    for r in units[u]: print('   ',r)
print('coverage',(used+C.area+WU.intersection(O).area+band.area)/O.area)
