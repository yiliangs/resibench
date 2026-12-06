import json, math, re
from shapely.geometry import Polygon
txt=open('prompt.md').read()
m=re.search(r'\{"floor_id".*\}\]\}', txt)
d=json.loads(m.group(0))
json.dump(d,open('input.json','w'))
O=Polygon(d['outline'])
# principal axis
import numpy as np
mrr=O.minimum_rotated_rectangle
print(list(mrr.exterior.coords))
c=list(mrr.exterior.coords)
for i in range(4):
    dx=c[i+1][0]-c[i][0];dy=c[i+1][1]-c[i][1]
    print(math.hypot(dx,dy), math.degrees(math.atan2(dy,dx)))
