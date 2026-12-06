import json, math
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
coords = list(out.exterior.coords)
edges = []
for a,b in zip(coords[:-1], coords[1:]):
    dx, dy = b[0]-a[0], b[1]-a[1]
    edges.append((math.hypot(dx,dy), math.atan2(dy,dx), a, b))
edges.sort(reverse=True)
for L,ang,a,b in edges[:6]:
    print(round(L,2), round(math.degrees(ang),3), a, b)

# use weighted mean of angles near 36 deg
import numpy as np
angs = [ang for L,ang,a,b in edges if L>2 and abs(math.degrees(ang)%90-36)<2]
# unwrap modulo 90
vals = [ (math.degrees(ang)%90) for L,ang,a,b in edges if L>2 and abs(math.degrees(ang)%90-36)<2]
w = [L for L,ang,a,b in edges if L>2 and abs(math.degrees(ang)%90-36)<2]
theta = sum(v*wi for v,wi in zip(vals,w))/sum(w)
print('theta', theta)
th = math.radians(theta)
c,s = math.cos(th), math.sin(th)
def rot(p):
    x,y = p
    return (round(x*c+y*s,3), round(-x*s+y*c,3))
print('outline rotated:')
print([rot(p) for p in coords[:-1]])
for core in data['cores']:
    print(core['type'], [rot(p) for p in core['polygon']])
