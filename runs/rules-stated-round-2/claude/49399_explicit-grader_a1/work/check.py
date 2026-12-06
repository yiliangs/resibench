import sys, json
from base import *
from layout import *
from shapely.geometry import Point
polys=build(F,walls)
tot=0
assigned={}
for i,p in enumerate(polys):
    labs=[l for l in labels if p.contains(Point(l['at']))]
    assigned[i]=labs
    if len(labs)!=1:
        print('POLY',i,round(p.area,2),[tuple(round(v,1) for v in p.representative_point().coords[0])],'labels',labs)
units={}
for i,p in enumerate(polys):
    if len(assigned[i])==1:
        l=assigned[i][0]
        mrr=p.minimum_rotated_rectangle
        xs=list(mrr.exterior.coords)
        import math
        e1=math.dist(xs[0],xs[1]); e2=math.dist(xs[1],xs[2])
        s,lg=min(e1,e2),max(e1,e2)
        print(l.get('unit','-'),l['type'],round(p.area,2),'rect %.2fx%.2f fill %.2f'%(s,lg,p.area/mrr.area), 'nv',len(p.exterior.coords))
        if l['type']!='balcony':
            units.setdefault(l.get('unit','pub'),[]).append(p)
for u,ps in units.items():
    a=sum(p.area for p in ps)
    hull=unary_union(ps).convex_hull
    print('UNIT',u,round(a,2),'hull ratio %.3f'%(a/hull.area))
lab=sum(p.area for i,p in enumerate(polys) if len(assigned[i])>=1)
print('free total',sum(p.area for p in polys),'labelled',lab)
