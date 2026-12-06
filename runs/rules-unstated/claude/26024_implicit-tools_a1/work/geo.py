import json,math
from shapely.geometry import Polygon
from shapely import affinity
d=json.load(open('in.json'))
O=Polygon(d['outline'])
st=d['cores'][1]['polygon']
S=Polygon(st['exterior'],st['holes'])
sh=Polygon(d['cores'][0]['polygon'])
ang=-58.8
def rot(g): return affinity.rotate(g,ang,origin=(0,0))
for name,g in [('O',O),('S',S),('sh',sh)]:
    r=rot(g)
    print(name,[(round(x,2),round(y,2)) for x,y in r.exterior.coords])
    if name=='S': print([[(round(x,2),round(y,2)) for x,y in h.coords] for h in r.interiors])
