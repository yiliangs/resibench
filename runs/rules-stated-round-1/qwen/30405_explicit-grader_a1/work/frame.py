import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely.affinity import rotate, translate

TH = 37.3
data = json.load(open('input.json'))

def to_local(poly):
    p = rotate(Polygon(poly), -TH, origin=(0,0))
    return p

def loc(pts):
    a = math.radians(-TH)
    c,s = math.cos(a), math.sin(a)
    return [[round(x*c - y*s,2), round(x*s + y*c,2)] for x,y in pts]

outline_l = to_local(data['outline'])
print('outline local bounds', outline_l.bounds)
print('outline local pts:')
print(json.dumps(loc(data['outline'])))
for core in data['cores']:
    cl = to_local(core['polygon'])
    print(core['type'], 'bounds', [round(v,2) for v in cl.bounds])
    print(json.dumps(loc(core['polygon'])))
