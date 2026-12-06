import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
ang = math.radians(121.77)
eu = np.array([math.cos(ang), math.sin(ang)])
ev = np.array([math.cos(ang - math.pi/2), math.sin(ang - math.pi/2)])  # perpendicular, rotate -90
origin = np.array([29.13, 0.0])

def to_local(p):
    d = np.array(p) - origin
    return (float(d @ eu), float(d @ ev))

def to_world(u, v):
    p = origin + u*eu + v*ev
    return [round(float(p[0]), 2), round(float(p[1]), 2)]

if __name__ == '__main__':
    print('outline local (u,v):')
    for p in data['outline']:
        u, v = to_local(p)
        print('%7.2f %7.2f   world %s' % (u, v, p))
    for c in data['cores']:
        print(c['type'], 'area', Polygon(c['polygon']).area)
        for p in c['polygon']:
            u, v = to_local(p)
            print('  %7.2f %7.2f' % (u, v))
