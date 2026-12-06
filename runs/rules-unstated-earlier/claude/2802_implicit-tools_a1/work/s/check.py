import json,math,sys
exec(open('/home/agent/work/inp.py').read())
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
from collections import defaultdict
L=json.load(open(sys.argv[1]))
O=Polygon(D['outline']); F=L['facade']
inner=O.buffer(-F,join_style=2)
band=O.difference(inner)
cores=[]
for co in D['cores']:
    pg=co['polygon']; P=Polygon(pg) if isinstance(pg,list) else Polygon(pg['exterior'],pg['holes'])
    cores.append((co['type'],P))
wb=[];zl=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wb.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls.buffer(0.002,cap_style=2))
WU=unary_union(wb)
for t,P in cores:
    ov=WU.intersection(P).area+band.intersection(P).area*0
    if WU.intersection(P).area>1e-4: print('WALL OVERLAPS CORE',t,WU.intersection(P).area)
free=inner.difference(WU).difference(unary_union([P for _,P in cores])).difference(unary_union(zl) if zl else Polygon())
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
lab={}
for i,lb in enumerate(L['labels']):
    p=Point(lb['at']); hit=[j for j,pg in enumerate(polys) if pg.contains(p)]
    if not hit: print('LABEL MISS',lb); continue
    if hit[0] in lab: print('DOUBLE LABEL',lb,lab[hit[0]])
    lab[hit[0]]=lb
ua=defaultdict(float)
for j,pg in enumerate(polys):
    if j in lab:
        lb=lab[j]; print(f"{lb.get('unit','-')} {lb['type']:10s} {pg.area:6.2f}")
        if lb['type']!='balcony' and 'unit' in lb: ua[lb['unit']]+=pg.area
    elif pg.area>0.05: print('UNLABELED',round(pg.area,2),pg.representative_point())
print(dict(ua))
# doors: find spaces on both sides
for dd in L['doors']:
    p=Point(dd['at']); near=[j for j,pg in enumerate(polys) if pg.distance(p)<0.2 and j in lab]
    print(dd['kind'],dd['width'],[ (lab[j].get('unit','-'),lab[j]['type']) for j in near], 'core' if any(P.distance(p)<0.2 for _,P in cores) else '')
