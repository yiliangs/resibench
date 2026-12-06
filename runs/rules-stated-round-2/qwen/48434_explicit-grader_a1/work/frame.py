import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.affinity import rotate

inp = json.load(open('/home/agent/work/input.json'))
poly = Polygon(inp['outline'])
coords = list(poly.exterior.coords)
# weighted mean angle near 47 deg using doubled-angle trick mod 90
num=0; den=0; wsum=0
for a,b in zip(coords[:-1], coords[1:]):
    dx,dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx,dy)
    if L < 0.3: continue
    ang = math.atan2(dy,dx) % (math.pi/2)
    num += L*math.sin(4*ang); den += L*math.cos(4*ang); wsum+=L
theta = math.atan2(num,den)/4
print('theta deg', math.degrees(theta))

def to_local(g):
    return rotate(g, -math.degrees(theta), origin=(0,0))

lp = to_local(poly)
print('local bounds', [round(v,2) for v in lp.bounds])
print('local area', lp.area)
# print local outline vertices
print('local outline:')
print([[round(x,2),round(y,2)] for x,y in lp.exterior.coords])
for c in inp['cores']:
    cp = to_local(Polygon(c['polygon']))
    print(c['type'], 'bounds', [round(v,2) for v in cp.bounds], 'area', round(cp.area,2))
    print('  ', [[round(x,2),round(y,2)] for x,y in cp.exterior.coords])
json.dump({'theta': theta}, open('/home/agent/work/frame.json','w'))
