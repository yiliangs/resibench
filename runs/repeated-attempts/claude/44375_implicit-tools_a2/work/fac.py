import json
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from data import OUT, stair, elev
L=json.load(open('layout.json')); F=L['facade']
inner=OUT.buffer(-F,join_style=2)
band=OUT.difference(inner)
S=unary_union([band,stair,elev]+[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0])
free=OUT.difference(S)
zl=unary_union([LineString(w['path']).buffer(0.001,cap_style=2) for w in L['walls'] if w['thickness']==0])
free=free.difference(zl)
for lab in L['labels']:
    if lab['type'] in ('living','bedroom','kitchen'):
        g=[g for g in free.geoms if g.contains(Point(lab['at']))][0]
        print(lab.get('unit'),lab['type'],round(g.exterior.intersection(inner.exterior.buffer(0.02)).length,2))
