import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
import numpy as np

data = json.load(open('/home/agent/work/dev/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'valid', outline.is_valid)
core = Polygon(data['cores'][0]['polygon'])
print('core area', core.area)
# edge directions
pts = data['outline']
from collections import Counter
angles = []
for i in range(len(pts)):
    a = np.array(pts[i]); b = np.array(pts[(i+1)%len(pts)])
    d = b-a; L = np.linalg.norm(d)
    if L > 1.0:
        ang = math.degrees(math.atan2(d[1], d[0])) % 180
        angles.append((round(ang,1), round(L,2)))
print(angles)
