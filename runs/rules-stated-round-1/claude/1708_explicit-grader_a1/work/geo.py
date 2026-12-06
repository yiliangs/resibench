import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
th=math.atan2(1.44,12.18)
c,s=math.cos(th),math.sin(th)
O=(3.31,0.0)
def toL(p): x,y=p[0]-O[0],p[1]-O[1]; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print(math.degrees(th))
print([toL(p) for p in d['outline']])
for co in d['cores']:
    pg=co['polygon']; ex=pg['exterior'] if isinstance(pg,dict) else pg
    print(co['type'],[toL(p) for p in ex])
    if isinstance(pg,dict): print(' holes',[[toL(p) for p in h] for h in pg['holes']])
