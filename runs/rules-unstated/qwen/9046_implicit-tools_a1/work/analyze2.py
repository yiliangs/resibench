import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])

# frame aligned with NE facade / core squares
ang = math.atan2(-0.6890, 0.7248)
d = np.array([math.cos(ang), math.sin(ang)])
n = np.array([-d[1], d[0]])
O = np.array([17.0, 31.94])  # stair1 centroid

def uv(p):
    p = np.asarray(p, float)
    return np.array([np.dot(p-O, d), np.dot(p-O, n)])
def xy(q):
    return O + q[0]*d + q[1]*n

V = np.array([uv(v) for v in D['outline']])
print('u range', round(V[:,0].min(),2), round(V[:,0].max(),2))
print('v range', round(V[:,1].min(),2), round(V[:,1].max(),2))
# print vertices sorted by u with v, to see the two facade profiles
idx = np.argsort(V[:,0])
for i in idx:
    print(f'u={V[i,0]:7.2f} v={V[i,1]:7.2f}   xy={D["outline"][i]}')
