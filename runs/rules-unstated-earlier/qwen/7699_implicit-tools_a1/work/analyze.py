import json, re, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

txt = open('/home/agent/work/prompt.md').read()
m = re.search(r'```json\n(.*?)\n```', txt, re.S)
data = json.loads(m.group(1))
json.dump(data, open('/home/agent/work/input.json','w'))

outline = Polygon(data['outline'])
print('area', outline.area, 'claimed', data['plate_area'])

# find dominant directions from long edges
coords = data['outline']
edges = []
for i in range(len(coords)):
    a = coords[i]; b = coords[(i+1)%len(coords)]
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx,dy)
    if L > 2:
        ang = math.degrees(math.atan2(dy,dx)) % 180
        edges.append((round(ang,2), round(L,2), a, b))
from collections import Counter
c = Counter()
for ang,L,a,b in edges:
    c[round(ang)] += L
print(c.most_common(10))
