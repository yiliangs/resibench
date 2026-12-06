import json
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
u = np.array([0.89936785, -0.43719271]); v = np.array([0.43719271, 0.89936785])
R = np.array([u, v])
def stp(pts): return [tuple(R @ np.array(p)) for p in pts]
outline = Polygon(stp(data['outline']))
cores = [Polygon(stp(c['polygon'])) for c in data['cores']]
FAC=0.3
facade_band = outline.difference(outline.buffer(-FAC))
usable = outline.difference(facade_band)
for c in cores: usable = usable.difference(c)

Tsplit=23.75
def zone_area(poly):
    return usable.intersection(poly).area

def report(X0,X1,X3):
    # unit0: s<=-1.14 full  +  -1.14<=s<=X0, t>=Tsplit  (minus landingA which is inside)
    u0 = zone_area(box(-20,10,-1.14,40)) + zone_area(box(-1.14,Tsplit,X0,40))
    # landingA s[-2.26,-1.14] t[23.69,24.99] is inside unit0 region -> subtract
    landA = zone_area(box(-2.26,23.69,-1.14,24.99))
    u0 -= landA
    # unit1: -1.14<=s<=X0 t<=Tsplit  +  X0<=s<=X1 full
    u1 = zone_area(box(-1.14,10,X0,Tsplit)) + zone_area(box(X0,10,X1,40))
    # unit2: X1<=s<=13.01 full + above landingC s[13.01,15.41] t[24.8,40]
    u2 = zone_area(box(X1,10,13.01,40)) + zone_area(box(13.01,24.8,15.41,40))
    # unit3: 15.41<=s<=X3 full
    u3 = zone_area(box(15.41,10,X3,40))
    # unit4: X3<=s<=40 full minus landingB s[29.57,31.97] t[23.5,24.8]
    u4 = zone_area(box(X3,10,41,40)) - zone_area(box(29.57,23.5,31.97,24.8))
    landC = zone_area(box(13.01,23.5,15.41,24.8))
    landB = zone_area(box(29.57,23.5,31.97,24.8))
    print(f'X0={X0} X1={X1} X3={X3}')
    print(f'  gross u0={u0:6.1f} (net~{u0-6:5.1f}, tgt122)  u1={u1:6.1f}(~{u1-5:5.1f},72)  u2={u2:6.1f}(~{u2-5:5.1f},72)  u3={u3:6.1f}(~{u3-5:5.1f},72)  u4={u4:6.1f}(~{u4-5:5.1f},64)')
    print(f'  landA={landA:.1f} landC={landC:.1f} landB={landB:.1f}  sum_units={u0+u1+u2+u3+u4:.1f}')

for X0 in [2.5,3.0,3.5]:
    for X1 in [7.5,8.0,8.5]:
        for X3 in [23.0,24.0,25.0]:
            report(X0,X1,X3)
