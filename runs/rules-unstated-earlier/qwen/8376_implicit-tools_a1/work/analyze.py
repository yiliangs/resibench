import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
import numpy as np

DATA = json.load(open('/home/agent/work/input.json'))
outline = DATA['outline']
cores = DATA['cores']

O = np.array([19.99, 0.0])
u = np.array([-0.4457, 0.8951]); u = u/np.linalg.norm(u)
v = np.array([0.8951, 0.4457]); v = v/np.linalg.norm(v)

def to_st(p):
    d = np.array(p) - O
    return [round(float(d@u),2), round(float(d@v),2)]

def to_xy(s,t):
    p = O + s*u + t*v
    return [round(float(p[0]),2), round(float(p[1]),2)]

print("OUTLINE in (s,t):")
print([to_st(p) for p in outline])
print("\nCORES in (s,t):")
for c in cores:
    poly = c['polygon']
    if isinstance(poly, dict):
        print(c['type'], {k:[to_st(p) for p in ring] for k,ring in poly.items()})
    else:
        print(c['type'], [to_st(p) for p in poly])

P = Polygon(outline)
print("\nplate area:", P.area)
for c in cores:
    poly = c['polygon']
    if isinstance(poly, dict):
        cp = Polygon(poly['exterior'], poly.get('holes',[]))
    else:
        cp = Polygon(poly)
    print(c['type'], 'area', round(cp.area,2), 'bounds_st', [to_st(p) for p in cp.exterior.coords])
