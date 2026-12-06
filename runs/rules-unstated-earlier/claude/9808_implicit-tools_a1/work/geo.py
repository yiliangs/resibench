import json,math
from shapely.geometry import Polygon
d=json.loads(open('in.json').read())
th=math.atan2(7.39,17.78)
c,s=math.cos(th),math.sin(th)
def toL(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print(math.degrees(th))
print([toL(p) for p in d['outline']])
for k in d['cores']: print(k['type'],[toL(p) for p in k['polygon']])
