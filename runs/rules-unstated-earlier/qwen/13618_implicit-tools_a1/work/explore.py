import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'valid', outline.is_valid)

# building axis from staircase C edge
import numpy as np
u = np.array([2.16, -1.05]); u = u/np.linalg.norm(u)
v = np.array([-u[1], u[0]])
print('u', u, 'v', v)

def to_st(p):
    p = np.array(p)
    return [round(float(p@u),3), round(float(p@v),3)]
def to_xy(p):
    p = np.array(p)
    q = p[0]*u + p[1]*v
    return [round(float(q[0]),3), round(float(q[1]),3)]

print('outline in (s,t):')
for p in data['outline']:
    print(to_st(p), p)
print('cores:')
for c in data['cores']:
    print(c['type'], [to_st(p) for p in c['polygon']])
    print('  area', Polygon(c['polygon']).area)
sts = np.array([to_st(p) for p in data['outline']])
print('s range', sts[:,0].min(), sts[:,0].max())
print('t range', sts[:,1].min(), sts[:,1].max())
