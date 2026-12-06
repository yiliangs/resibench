import json
import numpy as np
from shapely.geometry import Polygon, box
data = json.load(open('/home/agent/work/input.json'))
u = np.array([0.89936785, -0.43719271]); v = np.array([0.43719271, 0.89936785])
R = np.array([u, v])
def stp(pts): return [tuple(R @ np.array(p)) for p in pts]
outline = Polygon(stp(data['outline']))
cores = [Polygon(stp(c['polygon'])) for c in data['cores']]
stairA, stairB, stairC = cores[0], cores[1], cores[2]
FAC=0.25
usable = outline.difference(outline.difference(outline.buffer(-FAC)))
for c in cores: usable = usable.difference(c)
UCbot=29.57; UCtop=30.82
def za(p): return usable.intersection(p).area
# stubs
stubA = box(-1.14,23.69,0.06,UCbot)
stubC = box(15.41,23.5,16.61,UCbot)
def zones(b2,b0,stubB):
    u1 = za(box(-10,10,-1.14,UCbot))                 # stairA already excluded from usable
    u2 = za(box(0.06,10,b2,UCbot))
    u3 = za(box(b2,10,13.01,UCbot)) + za(box(13.01,23.5,15.41,UCbot))
    u0 = za(box(16.61,10,b0,UCbot))
    u4 = za(box(b0,10,41,UCbot)) - za(stubB)
    return u1,u2,u3,u0,u4
stubB = box(31.97,23.5,33.17,UCbot)
print('UC area', za(box(-10,UCbot,41,UCtop)))
print('stubA',za(stubA),'stubC',za(stubC),'stubB',za(stubB))
for b2 in [6.5,7.0,7.5]:
    for b0 in [29.57,30.0,30.5,31.0]:
        u1,u2,u3,u0,u4 = zones(b2,b0,stubB)
        print(f'b2={b2} b0={b0}: u1={u1:.1f}(72) u2={u2:.1f}(72) u3={u3:.1f}(72) u0={u0:.1f}(122) u4={u4:.1f}(64) sum={u1+u2+u3+u0+u4:.1f}')
