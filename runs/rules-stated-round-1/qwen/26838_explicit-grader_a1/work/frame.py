import json, math
from shapely.geometry import Polygon
from shapely.affinity import rotate

data = json.loads(open('input.json').read())
TH = 37.8

def to_uv(p, th=TH):
    a = math.radians(-th)
    return (p[0]*math.cos(a) - p[1]*math.sin(a), p[0]*math.sin(a) + p[1]*math.cos(a))

def to_xy(p, th=TH):
    a = math.radians(th)
    return (p[0]*math.cos(a) - p[1]*math.sin(a), p[0]*math.sin(a) + p[1]*math.cos(a))

if __name__ == '__main__':
    o = [to_uv(p) for p in data['outline']]
    print('outline uv:')
    for p in o:
        print(round(p[0],3), round(p[1],3))
    us = [p[0] for p in o]; vs = [p[1] for p in o]
    print('u range', min(us), max(us), 'v range', min(vs), max(vs))
    print('core uv:')
    for p in data['cores'][0]['polygon']:
        q = to_uv(p)
        print(round(q[0],3), round(q[1],3))
    print('core area', Polygon(data['cores'][0]['polygon']).area)
