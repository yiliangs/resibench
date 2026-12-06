import json, math
import numpy as np
from shapely.geometry import Polygon

inp = json.load(open('/home/agent/work/input.json'))
th = math.radians(39.46)
A = np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])  # rows a, b

def toloc(p):
    q = A @ np.array(p)
    return [round(q[0], 2), round(q[1], 2)]

def toglob(p):
    q = A.T @ np.array(p)
    return [round(q[0], 2), round(q[1], 2)]

if __name__ == '__main__':
    print('outline local:')
    print([toloc(p) for p in inp['outline']])
    o = Polygon([toloc(p) for p in inp['outline']])
    print('bounds', o.bounds, 'area', o.area)
    for c in inp['cores']:
        print(c['type'], [toloc(p) for p in c['polygon']])
        cp = Polygon([toloc(p) for p in c['polygon']])
        print('  bounds', [round(v,2) for v in cp.bounds], 'area', round(cp.area,2))
