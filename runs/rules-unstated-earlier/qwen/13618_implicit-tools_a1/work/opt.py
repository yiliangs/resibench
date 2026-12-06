import json
import numpy as np
from shapely.geometry import Polygon, box
data = json.load(open('/home/agent/work/input.json'))
u = np.array([0.89936785, -0.43719271]); v = np.array([0.43719271, 0.89936785])
R = np.array([u, v])
def stp(pts): return [tuple(R @ np.array(p)) for p in pts]
outline = Polygon(stp(data['outline']))
cores = [Polygon(stp(c['polygon'])) for c in data['cores']]
stairA, stairB, stairC = cores
FAC=0.2
usable = outline.difference(outline.difference(outline.buffer(-FAC)))
for c in cores: usable = usable.difference(c)
UCbot=29.62
def za(p): return usable.intersection(p).area
stubA = box(-1.14,23.69,0.06,UCbot)
stubB = box(31.97,23.5,33.17,UCbot)
WALL=4.0
tgt=[122,72,72,72,64]
def gross(b2,sc0,b0):
    stubC = box(sc0,23.5,sc0+1.2,UCbot)
    u1 = za(box(-10,10,-1.14,UCbot))
    u2 = za(box(0.06,10,b2,UCbot))
    u3 = za(box(b2,10,13.01,UCbot)) + za(box(13.01,23.5,sc0,UCbot))
    u0 = za(box(sc0+1.2,10,b0,UCbot))
    u4 = za(box(b0,10,41,UCbot)) - za(stubB)
    return np.array([u0,u1,u2,u3,u4])
best=None
for b2 in np.arange(6.8,8.0,0.1):
    for sc0 in np.arange(15.41,17.0,0.2):
        for b0 in np.arange(28.5,31.5,0.25):
            g=gross(b2,sc0,b0)
            net=g-WALL
            dev=net-np.array(tgt)
            score=np.max(np.abs(dev))
            if best is None or score<best[0]:
                best=(score,b2,sc0,b0,g,net,dev)
score,b2,sc0,b0,g,net,dev=best
print('best maxdev',round(score,2),'b2',round(b2,2),'sc0',round(sc0,2),'b0',round(b0,2))
print('gross',np.round(g,1))
print('net  ',np.round(net,1))
print('dev  ',np.round(dev,1))
print('sum net',round(net.sum(),1))
