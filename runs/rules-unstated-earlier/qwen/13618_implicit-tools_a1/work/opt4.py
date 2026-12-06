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
UCbot=29.62; TOP=30.87
def za(p): return usable.intersection(p).area
stubA = box(-2.26,23.69,-1.14,UCbot)
WALL=4.0
tgt=np.array([122,72,72,72,64])
def gross(b2,sc0,sw0):
    stubC = box(sc0,23.5,sc0+1.2,UCbot)
    stubB = box(sw0,23.5,31.97,UCbot)
    u1 = za(box(-10,10,-1.14,TOP)) - za(stubA)
    u2 = za(box(-1.14,10,b2,UCbot))
    u3 = za(box(b2,10,13.01,UCbot)) + za(box(13.01,23.5,sc0,UCbot))
    u0 = za(box(sc0+1.2,10,29.57,UCbot)) - za(box(sw0,23.5,29.57,UCbot))
    u4 = za(box(31.97,10,41,UCbot))
    return np.array([u0,u1,u2,u3,u4])
best=None
for b2 in np.arange(5.0,7.5,0.1):
    for sc0 in np.arange(13.6,15.01,0.2):
        for sw0 in np.arange(27.0,29.5,0.25):
            g=gross(b2,sc0,sw0); net=g-WALL; dev=net-tgt
            score=np.max(np.abs(dev))
            if best is None or score<best[0]: best=(score,b2,sc0,sw0,g,net,dev)
score,b2,sc0,sw0,g,net,dev=best
print('maxdev',round(score,2),'b2',round(b2,2),'sc0',round(sc0,2),'sw0',round(sw0,2))
print('gross',np.round(g,1)); print('net',np.round(net,1)); print('dev',np.round(dev,1)); print('sum',round(net.sum(),1))
print('UC',za(box(-1.14,UCbot,41,TOP)))
