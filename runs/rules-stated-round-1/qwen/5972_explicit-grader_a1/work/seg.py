import json, math
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/input.json').read())
phi = math.radians(7.9)
c, s = math.cos(phi), math.sin(phi)
R = np.array([[c, s], [-s, c]])
def to_local(p): return (R @ np.array(p).T).T
def to_global(p): return (R.T @ np.array(p).T).T

ol = Polygon(to_local(data['outline']))
cores = [Polygon(to_local(k['polygon'])) for k in data['cores']]
free = ol.difference(unary_union(cores))

def slab(u0, u1):
    return free.intersection(box(-100, u0, 100, u1))

# core zones
zones = [(7.402,10.206),(27.075,29.859),(46.764,49.531)]
segs = [(-2.4,7.402),(10.206,27.075),(29.859,46.764),(49.531,59.4)]
for a,b in segs:
    print('segment', a, b, 'gross free area', round(slab(a,b).area,2))
for a,b in zones:
    print('core zone', a, b, 'free area', round(slab(a,b).area,2))
# west band in each core zone (v < staircase west edge)
for (a,b),vw in zip(zones,[18.494,17.406,16.221]):
    print('west band', a,b, round(slab(a,b).intersection(box(-100,-100,vw,100)).area,2))
print('total free', free.area)
# width profile
for u in [-2,-1,0,2,4,6,7,9,11,13,15,17,19,21,23,25,27,29,31,33,35,37,39,41,43,45,47,49,51,53,55,57,59]:
    sl = ol.intersection(box(-100,u-0.01,100,u+0.01))
    if sl.area>0:
        bnds=sl.bounds
        print(u, 'v', round(bnds[0],2), round(bnds[2],2), 'w', round(bnds[2]-bnds[0],2))
