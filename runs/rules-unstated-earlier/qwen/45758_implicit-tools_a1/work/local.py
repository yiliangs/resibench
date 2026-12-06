import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
TH = math.radians(-19.08)
C, S = math.cos(TH), math.sin(TH)
R = np.array([[C, -S], [S, C]])  # local -> global

def to_local(p):
    return np.array(p) @ R  # R.T applied: p @ R == R.T @ p

def to_global(p):
    return np.array(p) @ R.T

if __name__ == '__main__':
    ol = to_local(data['outline'])
    print('outline local bbox', ol.min(axis=0), ol.max(axis=0))
    for p in ol:
        print(round(p[0], 3), round(p[1], 3))
    print('---cores---')
    for c in data['cores']:
        cl = to_local(c['polygon'])
        print(c['type'], 'bbox', np.round(cl.min(axis=0), 3), np.round(cl.max(axis=0), 3), 'area', Polygon(cl).area)
        for p in cl:
            print('  ', round(p[0], 3), round(p[1], 3))
