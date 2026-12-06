import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.loads(open('/home/agent/work/input.json').read())
phi = math.radians(7.9)
c, s = math.cos(phi), math.sin(phi)
R = np.array([[c, s], [-s, c]])  # local = R @ global ; v across, u along

def to_local(p):
    return (R @ np.array(p).T).T

def to_global(p):
    return (R.T @ np.array(p).T).T

ol = to_local(data['outline'])
print('outline local bounds v:', ol[:,0].min(), ol[:,0].max(), ' u:', ol[:,1].min(), ol[:,1].max())
P = Polygon(ol)
print('local area', P.area)
# print outline local vertices sorted by u to see the west/east edges
for i, p in enumerate(ol):
    print(i, round(p[0],3), round(p[1],3))
print('CORES')
for core in data['cores']:
    cl = to_local(core['polygon'])
    print(core['type'], 'v', round(cl[:,0].min(),3), round(cl[:,0].max(),3), 'u', round(cl[:,1].min(),3), round(cl[:,1].max(),3))
    print(np.round(cl,3).tolist())
