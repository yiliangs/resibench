import json,math
from shapely.geometry import Polygon
from shapely import affinity
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.degrees(math.atan2(-5.95,6.29))
print('ang',ang)
O=Polygon(d['outline'])
R=affinity.rotate(O,-ang,origin=(0,0))
print(R.bounds,R.area)
for p in R.exterior.coords: print('%.2f %.2f'%p)
for c in d['cores']:
    P=Polygon(c['polygon']); Q=affinity.rotate(P,-ang,origin=(0,0))
    print(c['type'],[('%.2f'%x,'%.2f'%y) for x,y in Q.exterior.coords])
