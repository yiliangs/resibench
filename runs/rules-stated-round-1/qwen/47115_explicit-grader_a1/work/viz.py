import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from render import render

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]

ANG = math.radians(-16.22)
a = (math.cos(ANG), math.sin(ANG))
n = (-math.sin(ANG), math.cos(ANG))
def st(p):
    return (p[0]*a[0]+p[1]*a[1], p[0]*n[0]+p[1]*n[1])
def world(s, t):
    return (s*a[0]+t*n[0], s*a[1]+t*n[1])

print('axis a', a, 'n', n)
print('outline s,t bounds:')
sts = [st(p) for p in data['outline']]
print('  s', round(min(x[0] for x in sts),2), round(max(x[0] for x in sts),2))
print('  t', round(min(x[1] for x in sts),2), round(max(x[1] for x in sts),2))
for c, poly in zip(data['cores'], cores):
    cs = [st(p) for p in c['polygon']]
    print(c['type'], 's', round(min(x[0] for x in cs),2), round(max(x[0] for x in cs),2),
          't', round(min(x[1] for x in cs),2), round(max(x[1] for x in cs),2))

layers = [(outline, (235,235,235))]
for c, poly in zip(data['cores'], cores):
    col = (200,60,60) if c['type']=='staircase' else ((60,90,200) if c['type']=='elevator' else (120,120,120))
    layers.append((poly, col))
# draw axis-frame grid lines every 5m in s and t
x0,y0,x1,y1 = outline.bounds
grid = []
smin = min(x[0] for x in sts); smax = max(x[0] for x in sts)
tmin = min(x[1] for x in sts); tmax = max(x[1] for x in sts)
import numpy as np
s = math.ceil(smin/5)*5
while s <= smax:
    p1 = world(s, tmin-2); p2 = world(s, tmax+2)
    grid.append(LineString([p1,p2]).buffer(0.03))
    s += 5
t = math.ceil(tmin/5)*5
while t <= tmax:
    p1 = world(smin-2, t); p2 = world(smax+2, t)
    grid.append(LineString([p1,p2]).buffer(0.03))
    t += 5
layers.append((unary_union(grid), (180,180,255)))
render('base.png', layers, (x0-1,y0-1,x1+1,y1+1), scale=14)
print('rendered base.png')
