import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
ang=math.atan2(-8.5,12.26)  # short edge direction
c,s=math.cos(-ang),math.sin(-ang)
def to_l(p): x,y=p; return (round(x*c-y*s,2), round(x*s+y*c,2))
L=[to_l(p) for p in O]
xs=[p[0] for p in L]; ys=[p[1] for p in L]
print(math.degrees(ang), min(xs),max(xs),min(ys),max(ys))
for p in L: print(p)
for co in d['cores']:
    pg=co['polygon']; ext=pg['exterior'] if isinstance(pg,dict) else pg
    print(co['type'],[to_l(p) for p in ext])
