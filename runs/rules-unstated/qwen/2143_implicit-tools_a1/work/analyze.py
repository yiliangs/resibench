import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
print('area', out.area, 'bounds', out.bounds, 'valid', out.is_valid)

# find dominant edge directions weighted by length
from collections import defaultdict
dirs = []
c = list(out.exterior.coords)
for a, b in zip(c[:-1], c[1:]):
    v = np.array(b) - np.array(a)
    L = np.linalg.norm(v)
    if L < 0.5: continue
    ang = math.degrees(math.atan2(v[1], v[0])) % 90.0
    dirs.append((L, ang, a, b))
dirs.sort(reverse=True)
for L, ang, a, b in dirs[:12]:
    print(round(L,2), round(ang,2), a, b)

tot = sum(d[0] for d in dirs)
# circular mean of angle*4 (mod 90)
s = sum(L*math.sin(math.radians(4*ang)) for L,ang,_,_ in dirs)
cc = sum(L*math.cos(math.radians(4*ang)) for L,ang,_,_ in dirs)
theta = math.degrees(math.atan2(s,cc))/4
print('dominant theta', theta, 'weight', math.hypot(s,cc)/tot)
