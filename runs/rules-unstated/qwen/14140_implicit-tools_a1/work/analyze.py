import json, math
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(data['outline'])
print('plate', outline.area, data['plate_area'])

# local frame: B=(0,6.64) south-west corner, u along long axis to C=(22.96,39.9), v to A=(10.12,0)
B = (0.0, 6.64)
import numpy as np
u = np.array([22.96-0.0, 39.9-6.64]); u = u/np.linalg.norm(u)
v = np.array([10.12-0.0, 0.0-6.64]); v = v/np.linalg.norm(v)
print('u', u, 'v', v, 'dot', u@v)

def loc(p):
    d = np.array(p)-np.array(B)
    return (round(float(d@u),2), round(float(d@v),2))
def glob(s,t):
    p = np.array(B)+s*u+t*v
    return [round(float(p[0]),2), round(float(p[1]),2)]

print('outline local:')
for p in data['outline']:
    print(loc(p), p)
print('cores local:')
for c in data['cores']:
    poly = c['polygon']
    if isinstance(poly, dict): poly = poly['exterior']
    print(c['type'], [loc(p) for p in poly], 'area', Polygon(poly).area)
