import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area)

# find dominant direction from long edges
coords = data['outline']
edges = []
n = len(coords)
for i in range(n):
    x1,y1 = coords[i]; x2,y2 = coords[(i+1)%n]
    L = math.hypot(x2-x1, y2-y1)
    ang = math.degrees(math.atan2(y2-y1, x2-x1)) % 180
    edges.append((L, ang, (x1,y1),(x2,y2)))
edges.sort(reverse=True)
for e in edges[:12]:
    print(round(e[0],2), round(e[1],2), e[2], e[3])
