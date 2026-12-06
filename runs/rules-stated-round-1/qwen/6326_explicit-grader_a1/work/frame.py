import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
ang = math.radians(71.6)
u = np.array([math.cos(ang), math.sin(ang)])
v = np.array([math.sin(ang), -math.cos(ang)])
R = np.array([u, v])

def T(p):
    q = R @ np.array(p)
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

def inv(q):
    p = R.T @ np.array(q)
    return [round(float(p[0]), 2), round(float(p[1]), 2)]

if __name__ == '__main__':
    print('outline in (s,t):')
    print([T(p) for p in data['outline']])
    for c in data['cores']:
        print(c['type'], [T(p) for p in c['polygon']])
    o = Polygon([T(p) for p in data['outline']])
    print('bounds', o.bounds, 'area', o.area)
