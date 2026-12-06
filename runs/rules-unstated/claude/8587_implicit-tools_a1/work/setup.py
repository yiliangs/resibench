import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(-3.11,10.07)
c,s=math.cos(-ang),math.sin(-ang)
def tol(p): return (p[0]*c - p[1]*s, p[0]*s+p[1]*c)
O=Polygon([tol(p) for p in d['outline']])
print(math.degrees(ang), O.bounds, O.area)
for p in d['outline']: print([round(v,2) for v in tol(p)])
for co in d['cores']:
    print(co['type'], [tuple(round(v,2) for v in tol(p)) for p in co['polygon']])
