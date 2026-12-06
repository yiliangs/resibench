import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
th=math.radians(43.3)
c,s=math.cos(th),math.sin(th)
def R(p): return (c*p[0]-s*p[1], s*p[0]+c*p[1])
O=[R(p) for p in d['outline']]
mx=min(p[0] for p in O); my=min(p[1] for p in O)
print('offset',mx,my)
def L(p):
    q=R(p); return (round(q[0]-mx,2),round(q[1]-my,2))
print('outline'); 
for p in d['outline']: print(L(p))
for co in d['cores']:
    print(co['type'],[L(p) for p in co['polygon']])
