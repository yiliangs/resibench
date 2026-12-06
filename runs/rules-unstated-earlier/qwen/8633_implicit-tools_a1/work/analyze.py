import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])
print('area', out.area, 'bounds', out.bounds)

# rotation to align long edges horizontal
p0 = np.array([0.0, 10.67]); p1 = np.array([58.49, 0.0])
d = p1 - p0
ang = math.atan2(d[1], d[0])
print('angle deg', math.degrees(ang))
c, s = math.cos(-ang), math.sin(-ang)
R = np.array([[c, -s], [s, c]])

def rot(p):
    return tuple(np.round(R @ np.array(p), 3))

def unrot(p):
    return tuple(np.round(R.T @ np.array(p), 3))

print('outline rotated:')
print([rot(p) for p in D['outline']])
print()
for i, co in enumerate(D['cores']):
    poly = Polygon(co['polygon'])
    b = poly.bounds
    print(i, co['type'], 'area %.2f' % poly.area, 'rot bounds',
          [round(v, 2) for v in (min(rot(p)[0] for p in co['polygon']),
                                min(rot(p)[1] for p in co['polygon']),
                                max(rot(p)[0] for p in co['polygon']),
                                max(rot(p)[1] for p in co['polygon']))])
print('total core area', sum(Polygon(c['polygon']).area for c in D['cores']))
print('perimeter', out.length)
