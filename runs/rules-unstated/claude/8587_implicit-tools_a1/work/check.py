import json,sys
from geo import *
from shapely.geometry import Point, MultiPolygon
from shapely.ops import unary_union
from collections import defaultdict
o=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
G=Polygon(d['outline']); f=o['facade']
band=G.difference(G.buffer(-f,join_style=2))
ws=[]
for w in o['walls']:
    if w['thickness']<=0: 
        ws.append(LineString(w['path']).buffer(0.001,cap_style=2)); continue
    ws.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
WU=unary_union(ws)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
free=G.difference(band).difference(WU).difference(cores)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
labs=defaultdict(list); area={}
units=defaultdict(float); tot=0
for i,pg in enumerate(polys):
    for l in o['labels']:
        if pg.contains(Point(l['at'])): labs[i].append(l)
for i,pg in enumerate(polys):
    if len(labs[i])!=1:
        if pg.area>0.05 or labs[i]: print('UNLAB/MULTI',round(pg.area,2),[ (l['type'],l.get('unit')) for l in labs[i]], [round(v,1) for v in tog_inv(pg.centroid)] if False else pg.centroid)
        continue
    l=labs[i][0]; tot+=pg.area
    print(l.get('unit'),l['type'],round(pg.area,2), 'w~',round(pg.minimum_rotated_rectangle.length/2 - 0,1) if False else '')
    if l['type']!='balcony' and 'unit' in l: units[l['unit']]+=pg.area
for l in o['labels']:
    if not any(pg.contains(Point(l['at'])) for pg in polys): print('LABEL IN WALL',l)
for u in sorted(units): print('unit',u,round(units[u],1),'target',d['programme'][u]['net_area'],round(units[u]/d['programme'][u]['net_area']*100-100,1),'%')
cov=(tot+band.area+WU.intersection(G).difference(band).area+cores.area)/G.area
print('coverage',round(cov,4))
# doors: check which spaces they connect
lab_of={}
for i,pg in enumerate(polys):
    if len(labs[i])==1: lab_of[i]=labs[i][0]
for dd in o['doors']:
    p=Point(dd['at']); near=[]
    for i,pg in enumerate(polys):
        if pg.distance(p)<0.4: near.append(lab_of.get(i,{'type':'?'}) )
    cn=cores.distance(p)<0.4
    s=[(n['type'],n.get('unit')) for n in near]
    if len(s)+cn!=2: print('DOOR?',dd,s,cn)
