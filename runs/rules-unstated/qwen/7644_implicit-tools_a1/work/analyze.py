import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
print('area', out.area, 'plate', data['plate_area'])
print('valid', out.is_valid, 'bounds', out.bounds)
V = data['outline']
n = len(V)
for i in range(n):
    a = np.array(V[i]); b = np.array(V[(i+1)%n])
    d = b-a; L = np.hypot(*d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 180
    print(i, V[i], V[(i+1)%n], round(L,2), round(ang,1))
