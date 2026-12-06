import json, math
import numpy as np
from shapely.geometry import Polygon

DATA = json.load(open('/home/agent/work/input.json'))
d = np.array([3,-2])/math.sqrt(13)
n = np.array([2,3])/math.sqrt(13)
OFF_U = -(np.array([0.28,31.0])@d)  # NW end at u'=0
OFF_V = np.array([15.38,19.36])@n   # lower facade NW line at v'=0

def rot(p):
    p=np.asarray(p,float)
    return np.array([p@d+OFF_U, p@n-OFF_V])
def inv(q):
    q=np.asarray(q,float)
    u=q[0]-OFF_U; v=q[1]+OFF_V
    return np.array([u*d[0]+v*n[0], u*d[1]+v*n[1]])

V=np.array(DATA['outline'])
RV=np.array([rot(v) for v in V])
print('rot bounds', RV.min(0).round(3), RV.max(0).round(3))
print('outline rot verts (u,v):')
print(RV.round(2).tolist())
for c in DATA['cores']:
    rc=np.array([rot(v) for v in c['polygon']])
    print(c['type'], 'area', round(Polygon(c['polygon']).area,2))
    print('  bounds', rc.min(0).round(2), rc.max(0).round(2))
    print('  verts', rc.round(2).tolist())
