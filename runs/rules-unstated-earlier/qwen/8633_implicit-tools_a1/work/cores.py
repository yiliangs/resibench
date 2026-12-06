import json, math
import numpy as np
from shapely.geometry import Polygon

D = json.load(open('/home/agent/work/input.json'))
p0 = np.array([0.0, 10.67]); p1 = np.array([58.49, 0.0])
ang = math.atan2(*(p1 - p0)[::-1])
c, s = math.cos(-ang), math.sin(-ang)
R = np.array([[c, -s], [s, c]])
rot = lambda p: tuple(np.round(R @ np.array(p), 3))

groups = {'W': [2, 4, 5, 11, 14, 17], 'M': [1, 8, 9, 10, 13, 16], 'E': [0, 3, 6, 7, 12, 15]}
for g, ids in groups.items():
    print('=== group', g)
    for i in ids:
        co = D['cores'][i]
        print(' ', i, co['type'], [rot(p) for p in co['polygon']])
