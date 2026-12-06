import json, math
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union

inp = json.load(open('input.json'))
fr = json.load(open('frame.json'))
theta = fr['theta']; minx=fr['minx']; miny=fr['miny']
t = math.radians(-theta)
def to_frame(p):
    x,y=p
    return (x*math.cos(t)-y*math.sin(t)-minx, x*math.sin(t)+y*math.cos(t)-miny)
def from_frame(p):
    u,v=p; u+=minx; v+=miny
    s=math.radians(theta)
    return (u*math.cos(s)-v*math.sin(s), u*math.sin(s)+v*math.cos(s))

outline_f = Polygon([to_frame(p) for p in inp['outline']])
cores_f = [Polygon([to_frame(p) for p in c['polygon']]) for c in inp['cores']]
print('outline bounds', outline_f.bounds)
for i,c in enumerate(cores_f): print('core',i,c.bounds, 'area',round(c.area,2))

# facade band
facade=0.3
inner = outline_f.buffer(-facade, join_style=2)
print('inner area', round(inner.area,2), 'facade band', round(outline_f.area-inner.area,2))

# left facade profile: for a given v, min u of inner
def left_u(v):
    ln = LineString([(-5,v),(20,v)])
    inter = inner.intersection(ln)
    if inter.is_empty: return None
    return inter.bounds[0]
for v in [0.5,2,4,6,7,8,9,10,11,12,14,15,17,19,21,23,25,26,27,28,30,32,33,35,37,39,41,42,43,44,46,48,49]:
    print('v',v,'left_u',round(left_u(v),3) if left_u(v) else None)
