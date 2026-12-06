import json, math
from shapely.geometry import Polygon
import numpy as np

inp = json.load(open('/home/agent/work/input.json'))
ANG = math.radians(56.78)
C, S = math.cos(ANG), math.sin(ANG)
# local u along 56.78 deg, v perpendicular (rotate by -ANG)
def to_local(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)
def to_world(p):
    u, v = p
    return (u*C - v*S, u*S + v*C)

if __name__ == '__main__':
    ol = [to_local(p) for p in inp['outline']]
    print('outline local:')
    for p in ol: print(round(p[0],3), round(p[1],3))
    us=[p[0] for p in ol]; vs=[p[1] for p in ol]
    print('u range', min(us), max(us), 'v range', min(vs), max(vs))
    core = inp['cores'][0]['polygon']
    cl = [to_local(p) for p in core['exterior']]
    print('core local:')
    for p in cl: print(round(p[0],3), round(p[1],3))
    print('core hole:', [(round(a,3),round(b,3)) for a,b in (to_local(p) for p in core['holes'][0])])
    cp = Polygon(cl, [[to_local(p) for p in h] for h in core['holes']])
    print('core area', cp.area, 'bounds', cp.bounds)
