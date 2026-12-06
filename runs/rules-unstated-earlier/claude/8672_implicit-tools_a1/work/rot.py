import json,math
from shapely.geometry import Polygon
d=json.load(open('inp.json'))
th=math.radians(9.8)
c,s=math.cos(th),math.sin(th)
def R(p): return (round(c*p[0]-s*p[1],2), round(s*p[0]+c*p[1],2))
o=[R(p) for p in d['outline']]
print(o)
for k in d['cores']:
    pts=[R(p) for p in k['polygon']]
    P=Polygon(pts); print(k['type'], [round(v,2) for v in P.bounds])
for k in d['cores']:
    if k['type'] in('elevator','staircase'): print(k['type'],[R(p) for p in k['polygon']])
