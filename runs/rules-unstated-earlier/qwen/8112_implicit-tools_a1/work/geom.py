import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))

# rotation: long axis direction from long facade edges
import numpy as np
edges = [((14.74,24.95),(18.83,30.42)), ((19.13,34.08),(20.97,36.54)),
         ((16.01,9.21),(20.43,15.13)), ((20.83,15.68),(24.79,20.97)),
         ((8.53,19.79),(10.43,22.32)), ((10.43,22.32),(12.14,24.6)),
         ((1.87,10.82),(3.65,13.21)), ((26.25,22.92),(28.79,26.32))]
vs = []
for a,b in edges:
    v = (b[0]-a[0], b[1]-a[1])
    n = math.hypot(*v)
    vs.append((v[0]/n, v[1]/n))
u = (sum(v[0] for v in vs)/len(vs), sum(v[1] for v in vs)/len(vs))
n = math.hypot(*u); u = (u[0]/n, u[1]/n)
w = (u[1], -u[0])   # perpendicular, points to SE side
THETA = math.degrees(math.atan2(u[1], u[0]))

def to_st(p):
    return (u[0]*p[0]+u[1]*p[1], w[0]*p[0]+w[1]*p[1])
def to_xy(p):
    return (u[0]*p[0]+w[0]*p[1], u[1]*p[0]+w[1]*p[1])

outline_st = [to_st(p) for p in DATA['outline']]
cores_st = [[to_st(p) for p in c['polygon']] for c in DATA['cores']]

if __name__ == '__main__':
    print('theta', THETA, 'u', u, 'w', w)
    poly = Polygon(outline_st)
    print('area', poly.area, 'given', DATA['plate_area'])
    print('bounds s,t', poly.bounds)
    for i,c in enumerate(cores_st):
        print('core', i, [(round(a,3),round(b,3)) for a,b in c], 'area', Polygon(c).area)
    print('outline vertices (s,t):')
    for p in outline_st:
        print(round(p[0],3), round(p[1],3))
