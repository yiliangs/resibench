import json, math
import numpy as np
from shapely.geometry import Polygon

TH = math.radians(37.5)
C, S = math.cos(TH), math.sin(TH)
R = np.array([[C, S], [-S, C]])   # world -> local
Rinv = R.T

def to_local(p):
    q = R @ np.array(p)
    return [round(q[0],3), round(q[1],3)]
def to_world(p):
    q = Rinv @ np.array(p)
    return [round(q[0],2), round(q[1],2)]

if __name__ == '__main__':
    data = json.load(open('/home/agent/work/dev/input.json'))
    ol = [to_local(p) for p in data['outline']]
    print('outline local:')
    for p in ol: print(p)
    core = [to_local(p) for p in data['cores'][0]['polygon']]
    print('core local:', core)
    P = Polygon(ol)
    print('bounds', P.bounds, 'area', P.area)
