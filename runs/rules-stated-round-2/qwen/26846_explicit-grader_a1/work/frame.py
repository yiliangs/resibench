import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.load(open('input.json'))
ang = math.radians(37.46)
u = np.array([math.cos(ang), math.sin(ang)])
v = np.array([-math.sin(ang), math.cos(ang)])
O = np.array([13.89, 0.0])

def to_local(p):
    d = np.array(p) - O
    return [round(float(d @ u), 3), round(float(d @ v), 3)]

def to_global(p):
    q = O + p[0]*u + p[1]*v
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

if __name__ == '__main__':
    print('outline local:')
    for p in data['outline']:
        print(to_local(p), p)
    print('core local:')
    for p in data['cores'][0]['polygon']:
        print(to_local(p), p)
    loc = Polygon([to_local(p) for p in data['outline']])
    print('local bounds', loc.bounds, 'area', loc.area)
