import json, numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.affinity import affine_transform

D = json.load(open("/home/agent/work/input.json"))
out = Polygon(D["outline"])

p1 = np.array([1.43,44.56]); p2 = np.array([12.54,52.98])
ev = (p2-p1)/np.linalg.norm(p2-p1)
eu = np.array([ev[1], -ev[0]])   # pointing down-right along the bar
O = p1
print("ev",ev,"eu",eu)

def to_local(p):
    p = np.asarray(p)-O
    return np.array([p@eu, p@ev])
def to_world(q):
    q=np.asarray(q)
    return O + q[0]*eu + q[1]*ev

L = np.array([to_local(p) for p in D["outline"]])
print("u range", L[:,0].min(), L[:,0].max())
print("v range", L[:,1].min(), L[:,1].max())
for i,(p,q) in enumerate(zip(D["outline"], L)):
    print(i, p, np.round(q,2))
