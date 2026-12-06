import json, math
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
print('area', out.area)

# find dominant edge directions weighted by length
from collections import Counter
dirs = []
coords = list(out.exterior.coords)
for a,b in zip(coords[:-1], coords[1:]):
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx,dy)
    ang = math.degrees(math.atan2(dy,dx)) % 90
    dirs.append((ang, L))
# cluster
tot = sum(L for _,L in dirs)
hist = Counter()
for ang,L in dirs:
    hist[round(ang)] += L
for k,v in sorted(hist.items(), key=lambda kv:-kv[1])[:10]:
    print(k, round(v,1))
