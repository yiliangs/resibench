import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity

txt = open('/home/agent/work/prompt.md').read()
s = txt.index('{"floor_id"')
e = txt.index('\n', s)
data = json.loads(txt[s:e])
json.dump(data, open('/home/agent/work/input.json','w'))
outline = Polygon(data['outline'])
print('area', outline.area, 'perimeter', outline.length)

# bar direction estimate
import numpy as np
theta = math.atan2(-0.483, 1.0)  # slope of long edges
deg = math.degrees(theta)
print('rotate deg', -deg)

def rot(p):
    return affinity.rotate(p, -deg, origin=(0,0))

o = rot(outline)
xs = [p[0] for p in o.exterior.coords]
ys = [p[1] for p in o.exterior.coords]
print('rot bounds', min(xs), min(ys), max(xs), max(ys))
print('rotated outline:')
for p in o.exterior.coords:
    print(f'  [{p[0]:.2f}, {p[1]:.2f}]')
for i,c in enumerate(data['cores']):
    cp = rot(Polygon(c['polygon']))
    print('core', i, c['type'], 'area', cp.area, 'bounds', cp.bounds)
    print('  ', [[round(x,2),round(y,2)] for x,y in cp.exterior.coords])
