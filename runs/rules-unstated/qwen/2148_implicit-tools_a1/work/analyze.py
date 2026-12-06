import json, math
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area)

# local frame: origin at (21.55,0), u along long edge toward (0,25.83)
ox, oy = 21.55, 0.0
dx, dy = 0.0-21.55, 25.83-0.0
L = math.hypot(dx, dy)
ux, uy = dx/L, dy/L          # u axis
vx, vy = -uy, ux             # v axis (perp, pointing to (32.2,8.93) side?)
print('u axis', ux, uy, 'v axis', vx, vy)
# check v direction sign with (32.2,8.93)
px, py = 32.2-ox, 8.93-oy
print('test v', px*vx+py*vy)

def to_local(p):
    x, y = p[0]-ox, p[1]-oy
    return (x*ux+y*uy, x*vx+y*vy)

def bbox_local(poly):
    pts = [to_local(p) for p in poly]
    us = [p[0] for p in pts]; vs = [p[1] for p in pts]
    return (round(min(us),2), round(min(vs),2), round(max(us),2), round(max(vs),2))

print('outline local bbox', bbox_local(data['outline']))
for c in data['cores']:
    print(c['type'], bbox_local(c['polygon']))
