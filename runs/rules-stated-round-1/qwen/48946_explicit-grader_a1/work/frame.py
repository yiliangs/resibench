import json, math
from shapely.geometry import Polygon
import numpy as np

data = json.load(open('/home/agent/work/input.json'))
pts = data['outline']
edges = list(zip(pts, pts[1:] + pts[:1]))
# weighted mean direction of edges near 65 deg mod 90 (long edges)
sx = sy = 0.0
for a, b in edges:
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.atan2(dy, dx)
    # fold to nearest of theta0 or theta0+180
    t0 = math.radians(-24.75)
    d = (ang - t0 + math.pi/2) % math.pi - math.pi/2
    if abs(d) < math.radians(4) and L > 1.0:
        sx += math.cos(2*d)*L
        sy += math.sin(2*d)*L
theta = t0 + math.atan2(sy, sx)/2
print('theta deg', math.degrees(theta))
c, s = math.cos(-theta), math.sin(-theta)
def tf(p):
    return (p[0]*c - p[1]*s, p[0]*s + p[1]*c)
loc = [tf(p) for p in pts]
xs = [p[0] for p in loc]; ys = [p[1] for p in loc]
print('local bbox', min(xs), min(ys), max(xs), max(ys))
print('local outline:')
for p in loc:
    print(f'  ({p[0]:.3f}, {p[1]:.3f})')
print('cores local:')
for core in data['cores']:
    print(core['type'], [(round(tf(p)[0],3), round(tf(p)[1],3)) for p in core['polygon']])
    print('  area', Polygon(core['polygon']).area)
json.dump({'theta': theta}, open('/home/agent/work/theta.json','w'))
