import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, transform

TH = math.radians(39.47487826538919)
C, S = math.cos(TH), math.sin(TH)
R = np.array([[C, S], [-S, C]])   # world -> local  (u along building long axis)

def to_local(p):
    a = np.asarray(p) @ R.T
    return a

def to_world(p):
    a = np.asarray(p) @ R
    return a

def poly_local(coords):
    return [tuple(np.round(to_local(c), 3)) for c in coords]

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
ol = poly_local(data['outline'])
print('OUTLINE local:')
for p in ol: print(p)
print('bounds local', Polygon(ol).bounds)
print()
for i, core in enumerate(data['cores']):
    print(i, core['type'], 'area', round(Polygon(core['polygon']).area,2), poly_local(core['polygon']))
