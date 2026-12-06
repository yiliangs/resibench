import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = data['outline']
poly = Polygon(outline)
print('area', poly.area, 'bounds', poly.bounds)

# long axis direction estimate
import numpy as np
# fit direction from long left-edge segments
segs = [((10.13,0),(9.25,7.11)), ((6.55,14.22),(5.81,20.19)), ((3.39,24.01),(2.83,28.52)), ((15.73,31.6),(16.92,21.94)), ((21.24,13.86),(22.61,2.81))]
dirs=[]
for a,b in segs:
    d=np.array([b[0]-a[0], b[1]-a[1]]); d=d/np.linalg.norm(d)
    if d[1]<0: d=-d
    dirs.append(d)
u=np.mean(dirs,axis=0); u=u/np.linalg.norm(u)
v=np.array([u[1],-u[0]])
print('u (long)',u,'v (width)',v)

def tf(p):
    return (round(p[0]*v[0]+p[1]*v[1],3), round(p[0]*u[0]+p[1]*u[1],3))
def inv(a,b):
    return (a*v[0]+b*u[0], a*v[1]+b*u[1])

print('outline in (a,b):')
for p in outline:
    print(tf(p))
print('cores:')
for c in data['cores']:
    print(c['type'], [tf(p) for p in c['polygon']])
