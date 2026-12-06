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
# stubs directly above staircase top edges
stubA = box(-2.26,23.69,-1.14,UCbot)
stubC = box(13.01,23.5,15.41,UCbot)
stubB = box(29.57,23.5,31.97,UCbot)
WALL=4.0
tgt=np.array([122,72,72,72,64])
def gross(b2,b0):
    u1 = za(box(-10,10,-2.26,UCbot))
    u2 = za(box(-1.14,10,b2,UCbot))
    u3 = za(box(b2,10,13.01,UCbot))
    u0 = za(box(15.41,10,b0,UCbot))
    u4 = za(box(b0,10,41,UCbot)) - za(stubB)
    return np.array([u0,u1,u2,u3,u4])
print('UC',za(box(-10,UCbot,41,31)),'stubA',za(stubA),'stubC',za(stubC),'stubB',za(stubB))
best=None
for b2 in np.arange(4.5,7.5,0.1):
    for b0 in np.arange(28.0,32.0,0.25):
        g=gross(b2,b0); net=g-WALL; dev=net-tgt
        score=np.max(np.abs(dev))
        if best is None or score<best[0]: best=(score,b2,b0,g,net,dev)
score,b2,b0,g,net,dev=best
print('maxdev',round(score,2),'b2',round(b2,2),'b0',round(b0,2))
print('gross',np.round(g,1)); print('net',np.round(net,1)); print('dev',np.round(dev,1)); print('sum',round(net.sum(),1))
