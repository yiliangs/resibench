import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import numpy as np

INP = json.load(open('/home/agent/work/input.json'))
outline_xy = Polygon(INP['outline'])
O = np.array([0.0, 31.64])
d = np.array([28.11, -31.64]); d /= np.linalg.norm(d)
n = np.array([-d[1], d[0]])
R = np.array([d, n])  # rows

def to_uv(p):
    q = np.asarray(p) - O
    return R @ q

def to_xy(p):
    return O + np.asarray(p) @ R

def poly_uv(coords):
    return Polygon([to_uv(p) for p in coords])

outline = poly_uv(INP['outline'])
cores = []
for c in INP['cores']:
    cores.append((c['type'], poly_uv(c['polygon'])))

if __name__ == '__main__':
    print('outline uv bounds', outline.bounds, 'area', outline.area)
    for t, p in cores:
        print(t, [tuple(round(v,3) for v in pt) for pt in p.exterior.coords], 'area', round(p.area,3))
