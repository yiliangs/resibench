import json, math
from shapely.geometry import Polygon

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = data['outline']
cores = data['cores']

# dominant direction from long edge (12.78,3.84)->(8.04,0.01)
import numpy as np
dx, dy = 8.04-12.78, 0.01-3.84
L = math.hypot(dx, dy)
a = (-dx/L, -dy/L)   # long-axis unit vector
b = (-a[1], a[0])    # perpendicular
print('a=', a, 'b=', b, 'angle deg', math.degrees(math.atan2(a[1], a[0])))

def to_st(p):
    x, y = p
    return (x*a[0]+y*a[1], x*b[0]+y*b[1])

def to_xy(p):
    s, t = p
    return (s*a[0]+t*b[0], s*a[1]+t*b[1])

print('OUTLINE in (s,t):')
for p in outline:
    s, t = to_st(p)
    print(f'  ({s:7.3f}, {t:7.3f})   xy={p}')

print('CORES in (s,t):')
for c in cores:
    print(c['type'], [(round(to_st(p)[0],3), round(to_st(p)[1],3)) for p in c['polygon']])

poly = Polygon(outline)
print('area', poly.area)
