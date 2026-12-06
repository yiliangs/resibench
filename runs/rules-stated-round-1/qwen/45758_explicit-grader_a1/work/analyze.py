import json, math
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
outline = data['outline']
poly = Polygon(outline)
print('area', poly.area, 'perimeter', poly.length)

# edge directions
from collections import defaultdict
edges = []
n = len(outline)
for i in range(n):
    x1,y1 = outline[i]; x2,y2 = outline[(i+1)%n]
    dx,dy = x2-x1, y2-y1
    L = math.hypot(dx,dy)
    ang = math.degrees(math.atan2(dy,dx)) % 180
    edges.append((L, ang, (x1,y1),(x2,y2)))
tot = sum(e[0] for e in edges)
# cluster mod 90
buckets = defaultdict(float)
for L,ang,_,_ in edges:
    buckets[round(ang%90)] += L
for k in sorted(buckets, key=lambda k:-buckets[k])[:12]:
    print('dir mod90', k, round(buckets[k],2), round(100*buckets[k]/tot,1))

# long edges
for L,ang,a,b in sorted(edges, reverse=True)[:14]:
    print(round(L,2), round(ang,2), a, b)
