import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import numpy as np

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
core = Polygon(data['cores'][0]['polygon'])
print('plate area', outline.area)

# local frame from core edge
p0 = np.array([6.62,10.64]); p1 = np.array([9.67,11.84])
u = (p1-p0)/np.linalg.norm(p1-p0)
v = np.array([u[1],-u[0]])
print('u',u,'v',v)

def loc(p):
    p=np.array(p)
    return (round(float(p@u),3), round(float(p@v),3))

print('outline local:')
for p in data['outline']:
    print(loc(p))
print('core local:')
for p in data['cores'][0]['polygon']:
    print(loc(p))
