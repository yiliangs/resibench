import json,math
from shapely.geometry import Polygon
d=json.loads(open('in.json').read())
th=math.atan2(1.04,23.89)
c,s=math.cos(th),math.sin(th)
def toL(p): x,y=p; return (round(c*x+s*y,2), round(-s*x+c*y,2))
print(math.degrees(th))
print([toL(p) for p in d['outline']])
for co in d['cores']: print(co['type'],[toL(p) for p in co['polygon']])
