import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
print('area', out.area, 'given', data['plate_area'])
pts = data['outline']
n = len(pts)
for i in range(n):
    a = np.array(pts[i]); b = np.array(pts[(i+1) % n])
    d = b - a
    L = np.hypot(*d)
    ang = math.degrees(math.atan2(d[1], d[0]))
    print(i, pts[i], pts[(i+1) % n], 'len %.2f ang %.2f' % (L, ang))
print()
for c in data['cores']:
    p = Polygon(c['polygon'])
    print(c['type'], 'area %.2f' % p.area, 'centroid', [round(v,2) for v in p.centroid.coords[0]], 'dist to outline boundary %.3f' % out.boundary.distance(p))
