import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import transform as shp_transform

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
print('plate area', outline.area)

# local frame: origin at lower-left corner (0,14.21), u along bottom edge to (46.08,0)
O = (0.0, 14.21)
dx, dy = 46.08 - 0.0, 0.0 - 14.21
n = math.hypot(dx, dy)
eu = (dx/n, dy/n)
ev = (-eu[1], eu[0])
print('eu', eu, 'ev', ev, 'len', n)

def to_local(p):
    x, y = p[0]-O[0], p[1]-O[1]
    return (x*eu[0]+y*eu[1], x*ev[0]+y*ev[1])

def to_world(p):
    return (O[0]+p[0]*eu[0]+p[1]*eu[1], O[1]+p[0]*eu[1]+p[1]*eu[0])

print('--- outline local ---')
for p in DATA['outline']:
    u, v = to_local(p)
    print(f'{u:8.3f} {v:8.3f}')
print('--- cores local ---')
for c in DATA['cores']:
    loc = [to_local(p) for p in c['polygon']]
    us = [p[0] for p in loc]; vs = [p[1] for p in loc]
    print(c['type'], 'u', round(min(us),3), round(max(us),3), 'v', round(min(vs),3), round(max(vs),3), 'area', round(Polygon(loc).area,2))
    for p in loc:
        print('   ', round(p[0],3), round(p[1],3))
