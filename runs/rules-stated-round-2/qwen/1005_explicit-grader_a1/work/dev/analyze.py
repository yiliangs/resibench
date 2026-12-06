import json, math
from shapely.geometry import Polygon, shape
from shapely import affinity

data = json.loads(open('/home/agent/work/dev/input.json').read())
out = Polygon(data['outline'])
print('outline area', out.area, 'valid', out.is_valid)
print('bounds', out.bounds)
# edge angles
pts = data['outline']
import collections
angs = collections.Counter()
for i in range(len(pts)):
    x1,y1 = pts[i]; x2,y2 = pts[(i+1)%len(pts)]
    dx,dy = x2-x1, y2-y1
    L = math.hypot(dx,dy)
    a = math.degrees(math.atan2(dy,dx)) % 180
    angs[round(a,1)] += L
for a,l in sorted(angs.items(), key=lambda kv:-kv[1])[:12]:
    print(a, round(l,2))
for c in data['cores']:
    p = Polygon(c['polygon']) if isinstance(c['polygon'], list) else shape(c['polygon'])
    print(c['type'], round(p.area,2), p.bounds)
