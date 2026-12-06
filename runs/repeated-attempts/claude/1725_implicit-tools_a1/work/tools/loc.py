import json,sys; sys.path.insert(0,'tools')
from frame import *
from shapely.geometry import Polygon
d=json.load(open('input.json'))
print('outline'); print([to_local(p) for p in d['outline']])
for c in d['cores']:
    p=c['polygon']; L=[to_local(q) for q in p]
    P=Polygon(L); print(c['type'], [round(v,2) for v in P.bounds], round(P.area,2))
