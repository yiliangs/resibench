import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
# long edge
ang=math.atan2(45.29-0.0,26.66-11.59)
th=ang-math.pi/2  # rotate so long dir is +y
c,s=math.cos(-th),math.sin(-th)
def fwd(p): x,y=p; return (c*x-s*y, s*x+c*y)
print(math.degrees(th))
L=[fwd(p) for p in O]
for i,p in enumerate(L): print(i, round(p[0],2), round(p[1],2))
for k in d['cores']:
    print(k['type'], [tuple(round(v,2) for v in fwd(p)) for p in k['polygon']])
