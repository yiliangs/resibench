import json, math
from shapely.geometry import Polygon
from shapely import affinity
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
T=25
P=Polygon(d['outline'])
def L(p): return affinity.rotate(p,-T,origin=(0,0))
PL=L(P)
print([ (round(x,2),round(y,2)) for x,y in PL.exterior.coords])
for c in d['cores']:
    g=L(Polygon(c['polygon']))
    print(c['type'],[(round(x,2),round(y,2)) for x,y in g.exterior.coords], round(g.area,2))
from shapely.geometry import box
for f in (0.3,0.4,0.45):
    inner=PL.buffer(-f,join_style=2)
    print(f, round(P.length,1), round(inner.area,1), 'W', round(inner.intersection(box(0,-5,15.04,10)).area,1),'E',round(inner.intersection(box(17.62,-5,40,10)).area,1))
    print(inner.intersection(box(0,-5,15.04,10)).bounds)
