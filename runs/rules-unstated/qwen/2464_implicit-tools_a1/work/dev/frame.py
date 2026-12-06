import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.loads(open('/home/agent/work/dev/input.json').read())
th = math.radians(24.52)
e1 = np.array([math.cos(th), math.sin(th)])
e2 = np.array([-math.sin(th), math.cos(th)])
R = np.array([e1, e2])  # local = R @ global
def to_local(p): return R @ np.array(p)
def to_global(p): return R.T @ np.array(p)

pts = np.array([to_local(p) for p in data['outline']])
print('local bounds', pts.min(axis=0), pts.max(axis=0))
for p in pts: print(np.round(p,3))
print('--- cores local ---')
for c in data['cores']:
    cp = np.array([to_local(p) for p in c['polygon']])
    print(c['type'], 'bounds', np.round(cp.min(axis=0),2), np.round(cp.max(axis=0),2))
