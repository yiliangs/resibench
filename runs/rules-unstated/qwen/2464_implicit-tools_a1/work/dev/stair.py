import json, math
import numpy as np
from shapely.geometry import Polygon
data = json.loads(open('/home/agent/work/dev/input.json').read())
th = math.radians(24.52)
R = np.array([[math.cos(th), math.sin(th)],[-math.sin(th), math.cos(th)]])
off = np.array([9.61, -5.91])
def L(p): return R @ np.array(p) - off
out = Polygon(data['outline'])
print('perimeter', out.length)
for c in data['cores']:
    print('---', c['type'])
    for p in c['polygon']:
        q = L(p)
        print(round(q[0],2), round(q[1],2))
