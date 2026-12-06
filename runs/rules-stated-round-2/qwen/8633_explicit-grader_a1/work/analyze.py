import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
print('outline area', outline.area)

# main direction from bottom edge (58.49,0)->(0,10.67)
theta = math.atan2(-10.67, 58.49)
c, s = math.cos(theta), math.sin(theta)
def fwd(p):  # rotated frame
    x, y = p
    return (x*c + y*s, -x*s + y*c)
def inv(p):
    u, v = p
    return (u*c - v*s, u*s + v*c)

print('theta deg', math.degrees(theta))
ob = [fwd(p) for p in data['outline']]
us = [p[0] for p in ob]; vs = [p[1] for p in ob]
print('outline u range', min(us), max(us), 'v range', min(vs), max(vs))

for i, core in enumerate(data['cores']):
    poly = core['polygon']
    pts = [fwd(p) for p in poly]
    cu = [p[0] for p in pts]; cv = [p[1] for p in pts]
    print(i, core['type'], 'u %.2f..%.2f v %.2f..%.2f area %.2f' % (min(cu), max(cu), min(cv), max(cv), Polygon(poly).area))

# bottom / top edge v values at sample x
for x in [0, 5, 10, 13, 20, 25, 30, 35, 40, 45, 50, 55, 58]:
    print('x', x, 'bottom v %.3f' % fwd((x, 10.67 - 0.18242*x))[1], 'top v %.3f' % fwd((x, 19.95 - 0.18182*(x-13.75)))[1])
