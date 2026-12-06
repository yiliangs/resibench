import json,pickle,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize,polylabel
d=json.load(open('in.json'))
L=json.load(open(sys.argv[1]))
OUT=Polygon(d['outline'])
inner=OUT.buffer(-L['facade'],join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
wp=[];zl=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wp.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls)
free=inner.difference(unary_union(wp)).difference(cores)
lines=unary_union([free.boundary]+zl)
faces=[f for f in polygonize(lines) if free.contains(f.representative_point())]
res={}
lab=L['labels']
used=set()
for f in faces:
    hits=[l for l in lab if f.contains(Point(l['at']))]
    if not hits:
        if f.area>0.05: print('UNLABELED',round(f.area,2),f.representative_point())
        continue
    if len(hits)>1: print('MULTI',hits)
    l=hits[0]; used.add(id(l))
    res.setdefault(l.get('unit'),[]).append((l['type'],round(f.area,2)))
for l in lab:
    if id(l) not in used: print('LABEL MISS',l)
tot=0
for k,v in sorted(res.items(),key=lambda x:str(x[0])):
    s=sum(a for _,a in v); print(k,round(s,1),v)
