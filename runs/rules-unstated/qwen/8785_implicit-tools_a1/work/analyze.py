import json, math
from shapely.geometry import Polygon, box
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area)

# rotated frame: u along band (east-south), v perpendicular (north-east)
import numpy as np
p0 = np.array([39.34, 0.0])
p1 = np.array([45.38, 14.48])
p2 = np.array([6.07, 30.91])
u = (p2 - p1); u = u/np.linalg.norm(u)   # top edge direction, pointing west-north
# we want s increasing eastward: use -u
u = -u
v = np.array([-u[1], u[0]])
print('u', u, 'v', v)
def to_st(p):
    d = np.array(p) - p0
    return [float(d@u), float(d@v)]
def to_xy(p):
    q = p0 + p[0]*u + p[1]*v
    return [round(float(q[0]),2), round(float(q[1]),2)]

ost = [to_st(p) for p in data['outline']]
print('outline s range', min(p[0] for p in ost), max(p[0] for p in ost))
print('outline t range', min(p[1] for p in ost), max(p[1] for p in ost))
for c in data['cores']:
    poly = c['polygon']
    st = [to_st(p) for p in poly]
    print(c['type'], 's', round(min(p[0] for p in st),2), round(max(p[0] for p in st),2),
          't', round(min(p[1] for p in st),2), round(max(p[1] for p in st),2), 'area', round(Polygon(poly).area,2))
# print outline vertices in st sorted to understand edges
for p in ost:
    print([round(x,2) for x in p])
