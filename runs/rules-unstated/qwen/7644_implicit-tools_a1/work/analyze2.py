import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, transform
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

data = json.load(open('/home/agent/work/input.json'))
V = np.array(data['outline'])

# fit dominant angle from long edges
dirs = []
n = len(V)
for i in range(n):
    d = V[(i+1)%n]-V[i]
    L = np.hypot(*d)
    if L > 1.5:
        a = math.atan2(d[1], d[0])
        a = a % (math.pi/2)
        dirs.append((a, L))
# circular mean with period pi/2
s = sum(L*math.sin(4*a) for a,L in dirs); c = sum(L*math.cos(4*a) for a,L in dirs)
ang = math.atan2(s,c)/4
print('dominant angle deg', math.degrees(ang))
th = ang
R = np.array([[math.cos(th), math.sin(th)],[-math.sin(th), math.cos(th)]])
W = V @ R.T
print('rotated bounds', W.min(0), W.max(0))
for i,(p,q) in enumerate(zip(V,W)):
    print(i, list(p), [round(x,2) for x in q])

def rot(poly):
    return np.array(poly) @ R.T

fig, ax = plt.subplots(figsize=(16,12))
ax.plot(*Polygon(V).exterior.xy, 'k-')
for c in data['cores']:
    cp = np.array(c['polygon'])
    ax.plot(*Polygon(cp).exterior.xy, 'r-')
ax.set_aspect('equal'); ax.grid(True, which='both', alpha=0.3)
ax.set_xticks(np.arange(0,52,2)); ax.set_yticks(np.arange(0,44,2))
fig.savefig('/home/agent/work/orig.png', dpi=110)

fig, ax = plt.subplots(figsize=(20,8))
ax.plot(*Polygon(W).exterior.xy, 'k-')
for c in data['cores']:
    cp = rot(c['polygon'])
    ax.plot(*Polygon(cp).exterior.xy, 'r-')
    print('core', [ [round(x,2) for x in p] for p in cp])
ax.set_aspect('equal'); ax.grid(True, which='both', alpha=0.3)
ax.set_xticks(np.arange(-5,60,1)); ax.set_yticks(np.arange(-5,30,1))
fig.savefig('/home/agent/work/rot.png', dpi=110)
