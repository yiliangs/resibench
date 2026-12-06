import json,sys; sys.path.insert(0,'tools')
from frame import *
from shapely.geometry import Polygon, box
d=json.load(open('input.json'))
O=Polygon([to_local(p) for p in d['outline']])
inner=O.buffer(-0.3,join_style=2)
print('outline area',O.area,'perim',O.length,'inner',inner.area)
cores=sum(Polygon([to_local(p) for p in c['polygon']]).area for c in d['cores']); print('cores',cores)
for a in range(-2,51,2):
    print(a, round(inner.intersection(box(a,0,a+2,30)).area,1))
