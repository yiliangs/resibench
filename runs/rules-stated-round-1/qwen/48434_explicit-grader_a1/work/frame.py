import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely import affinity

data = json.loads(open('/home/agent/work/input.json').read())
verts = np.array(data['outline'])
n = len(verts)
# long edges angle
segs = []
for i in range(n):
    p, q = verts[i], verts[(i+1)%n]
    L = np.linalg.norm(q-p)
    a = math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))
    segs.append((L, a%180, p, q))
segs.sort(key=lambda s: -s[0])
for L,a,p,q in segs[:12]:
    print(round(L,2), round(a,2), p, q)
# weighted mean angle mod 90 near 46.6
angs = []
wts = []
for L,a,p,q in segs:
    m = a % 90
    if 44 < m < 49:
        angs.append(m); wts.append(L)
theta = sum(a*w for a,w in zip(angs,wts))/sum(wts)
print('theta', theta, 'weight', sum(wts))
