import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
out=d['outline']
import numpy as np
ang=math.atan2(-0.82,3.76)
print(math.degrees(ang))
c,s=math.cos(-ang),math.sin(-ang)
def rot(p): return (round(c*p[0]-s*p[1],2), round(s*p[0]+c*p[1],2))
print([rot(p) for p in out])
for co in d['cores']: print(co['type'],[rot(p) for p in co['polygon']])
