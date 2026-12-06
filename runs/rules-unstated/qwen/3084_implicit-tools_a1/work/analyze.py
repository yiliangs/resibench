import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, data['plate_area'])

# axis direction from long edge
p0 = np.array([0.0,12.52]); p1 = np.array([17.12,19.78])
d = p1-p0; d/=np.linalg.norm(d)
theta = math.atan2(d[1],d[0])
print('theta deg', math.degrees(theta))
n = np.array([-d[1],d[0]])
origin = np.array([4.79,0.0])
R = np.array([d,n])  # rows

def to_local(pts):
    a = np.array(pts)-origin
    return a@R.T

def to_world(pts):
    a = np.array(pts)@R + origin
    return a

lo = to_local(data['outline'])
print('local outline:')
for p in lo: print('  %.2f %.2f'%tuple(p))
print('local bbox', lo.min(axis=0), lo.max(axis=0))
for c in data['cores']:
    lc = to_local(c['polygon'])
    print(c['type'], 'area %.2f'%Polygon(c['polygon']).area)
    print('   ', ' '.join('(%.2f,%.2f)'%tuple(p) for p in lc))
