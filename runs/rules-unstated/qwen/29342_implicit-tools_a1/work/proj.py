import json, math
from shapely.geometry import Polygon, shape

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area, data['plate_area'])

# local frame
import numpy as np
O = np.array([0.0, 10.15])
u = np.array([15.52, -10.15]); u = u/np.linalg.norm(u)
v = np.array([-u[1], u[0]])
R = np.array([u, v])  # rows

def to_local(p):
    return (np.array(p)-O) @ R.T

def to_world(p):
    return np.array(p) @ R + O

pts = np.array([to_local(p) for p in data['outline']])
print('local bbox', pts.min(axis=0), pts.max(axis=0))
for p, q in zip(data['outline'], pts):
    print(p, '->', round(q[0],3), round(q[1],3))

core = data['cores'][0]['polygon']
cp = np.array([to_local(p) for p in core['exterior']])
print('core local bbox', cp.min(axis=0), cp.max(axis=0))
for p, q in zip(core['exterior'], cp):
    print(p, '->', round(q[0],3), round(q[1],3))
corepoly = Polygon(core['exterior'], core['holes'])
print('core area', corepoly.area)
