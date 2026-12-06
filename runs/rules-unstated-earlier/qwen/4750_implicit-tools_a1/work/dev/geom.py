import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/dev/input.json'))
outline = Polygon(DATA['outline'])
# rotation: long edge (1.31,16.31)->(17.13,25.57)
p0 = np.array([1.31,16.31]); p1 = np.array([17.13,25.57])
d = p1-p0; th = math.atan2(d[1],d[0])
c,s = math.cos(th), math.sin(th)
R = np.array([[c,s],[-s,c]])
def to_local(pts):
    pts = np.atleast_2d(pts)
    return (pts-p0)@R.T
def to_world(pts):
    pts = np.atleast_2d(pts)
    return pts@R + p0

if __name__=='__main__':
    print('theta deg', math.degrees(th))
    L = to_local(DATA['outline'])
    print('local outline:')
    for p in L: print([round(v,3) for v in p])
    print('bounds', L.min(0), L.max(0))
    for core in DATA['cores']:
        print(core['type'], [list(map(lambda v: round(v,3), p)) for p in to_local(core['polygon'])])
    print('plate area', outline.area)
