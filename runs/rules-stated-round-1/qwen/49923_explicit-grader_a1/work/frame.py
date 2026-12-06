import json, math
from shapely.geometry import Polygon
import numpy as np

D = json.load(open('/home/agent/work/input.json'))
TH = math.radians(55.0)
C, S = math.cos(TH), math.sin(TH)

def to_loc(p):
    x, y = p
    return (x*C + y*S, x*S - y*C)

def to_glob(p):
    u, v = p
    return (u*C + v*S, u*S - v*C)

def core_poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p['holes'])
    return Polygon(p)

if __name__ == '__main__':
    loc = [to_loc(p) for p in D['outline']]
    us = [p[0] for p in loc]; vs = [p[1] for p in loc]
    print('u range', min(us), max(us), 'v range', min(vs), max(vs))
    print('outline local:')
    for p, q in zip(D['outline'], loc):
        print(p, '->', round(q[0],2), round(q[1],2))
    for c in D['cores']:
        cp = core_poly(c['polygon'])
        ext = [to_loc(p) for p in cp.exterior.coords]
        print(c['type'], [(round(a,2), round(b,2)) for a,b in ext])
        for h in cp.interiors:
            print('  hole', [(round(a,2), round(b,2)) for a,b in [to_loc(p) for p in h.coords]])
