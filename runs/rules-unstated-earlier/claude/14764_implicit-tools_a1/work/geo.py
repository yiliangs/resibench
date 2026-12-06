import json,math
from shapely.geometry import Polygon
from shapely import affinity
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=-math.degrees(math.atan2(-0.4,5.53))
O=Polygon(d['outline'])
R=lambda g: affinity.rotate(g,ang,origin=(0,0))
print(ang)
o=R(O); print([(round(x,2),round(y,2)) for x,y in o.exterior.coords])
for c in d['cores']:
    print(c['type'],[(round(x,2),round(y,2)) for x,y in R(Polygon(c['polygon'])).exterior.coords])
