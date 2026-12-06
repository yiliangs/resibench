import json,math
from shapely.geometry import Polygon
from shapely import affinity
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=Polygon(d['outline'])
# axis
ang=math.atan2(45.29,15.07)
th=math.degrees(ang)
print('angle',th)
def loc(p): return affinity.rotate(p,90-th,origin=(0,0))
R=loc(O)
minx,miny,_,_=R.bounds
def L(p): return affinity.translate(loc(p),-minx,-miny)
print([(round(x,2),round(y,2)) for x,y in L(O).exterior.coords])
for c in d['cores']:
    print(c['type'],[(round(x,2),round(y,2)) for x,y in L(Polygon(c['polygon'])).exterior.coords])
print(L(O).bounds, O.area)
