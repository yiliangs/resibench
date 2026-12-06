import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
ang = 25.0
out = Polygon(data['outline'])
o = affinity.rotate(out, -ang, origin=(0,0))
print('OUTLINE in rotated frame (s,t):')
print([(round(x,2), round(y,2)) for x,y in o.exterior.coords])
print('bounds', [round(v,2) for v in o.bounds])
for i,c in enumerate(data['cores']):
    p = affinity.rotate(Polygon(c['polygon']), -ang, origin=(0,0))
    print(i, c['type'], round(p.area,2), [(round(x,2), round(y,2)) for x,y in p.exterior.coords], 'bounds', [round(v,2) for v in p.bounds])
