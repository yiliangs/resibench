import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
print('area', out.area, 'plate', data['plate_area'])
# edge directions weighted
edges = []
c = list(out.exterior.coords)
tot = 0
for a, b in zip(c[:-1], c[1:]):
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    edges.append((L, ang, a, b))
    tot += L
edges.sort(reverse=True)
for L, ang, a, b in edges[:15]:
    print(round(L,2), round(ang,2), a, b)
print('perimeter', tot)
