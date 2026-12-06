import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.loads(open('/home/agent/work/dev/input.json').read())
out = Polygon(data['outline'])
print('outline area', out.area, 'bounds', out.bounds)
# dominant edge directions
pts = data['outline']
edges = []
for i in range(len(pts)):
    a=np.array(pts[i]); b=np.array(pts[(i+1)%len(pts)])
    d=b-a; L=np.linalg.norm(d)
    if L>3: edges.append((L, d/L, a, b))
for L,d,a,b in sorted(edges, reverse=True)[:10]:
    print(round(L,2), np.round(d,4), a, b, 'angle', round(math.degrees(math.atan2(d[1],d[0])),2))
cores=[Polygon(c['polygon']) for c in data['cores']]
print('core areas', [round(c.area,2) for c in cores], 'total', round(sum(c.area for c in cores),2))
