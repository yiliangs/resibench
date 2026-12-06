import json, math
from shapely.geometry import Polygon, shape
from shapely import affinity

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(data['outline'])

# estimate rotation from long elevator edge
import numpy as np
p = np.array(data['cores'][3]['polygon'])
d = p[1]-p[0]
theta = math.atan2(d[1], d[0])
print('theta deg', math.degrees(theta))
c, s = math.cos(theta), math.sin(theta)

def rot(pt):
    x, y = pt
    return (round(x*c + y*s, 3), round(-x*s + y*c, 3))

def rotpoly(poly):
    return [rot(pt) for pt in poly]

print('outline uv:')
print(rotpoly(data['outline']))
for core in data['cores']:
    poly = core['polygon']
    if isinstance(poly, dict):
        print(core['type'], 'ext', rotpoly(poly['exterior']))
        for h in poly['holes']:
            print('  hole', rotpoly(h))
    else:
        print(core['type'], rotpoly(poly))
