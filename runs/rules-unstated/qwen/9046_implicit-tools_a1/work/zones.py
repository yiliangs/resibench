import json, math
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import transform as stransform

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])
ang = math.atan2(-0.6890, 0.7248)
d = np.array([math.cos(ang), math.sin(ang)]); n = np.array([-d[1], d[0]])
O = np.array([17.0, 31.94])
def uv(p):
    p=np.asarray(p,float); return (float(np.dot(p-O,d)), float(np.dot(p-O,n)))
def xy(q):
    p=O+q[0]*d+q[1]*n; return (float(p[0]),float(p[1]))
# transform outline to uv polygon
outuv = Polygon([uv(v) for v in D['outline']])
print('area uv', outuv.area)
def slice_area(u0,u1,v0=-20,v1=20):
    return outuv.intersection(box(u0,v0,u1,v1)).area
zones = {
 'NW (u<-2.3)': slice_area(-20,-2.3),
 'SW1 (-2.3..2.3, v<-2.31)': slice_area(-2.3,2.3,-20,-2.31),
 'MID (2.3..21.5)': slice_area(2.3,21.5),
 'SW2 (21.5..26, v<-1.29)': slice_area(21.5,26,-20,-1.29),
 'SE (u>26)': slice_area(26,45),
}
for k,v in zones.items(): print(k, round(v,1))
print('sum', round(sum(zones.values()),1))
# facade band area
fac = outuv.area - outuv.buffer(-0.3).area
print('facade band area ~', round(fac,1))
# width profile: for given u, v extent of outline
for u in [-15,-13,-10,-6,-3,0,3,6,10,12,15,18,21,23,26,29,33,36,38]:
    s = outuv.intersection(box(u-0.01,-20,u+0.01,20))
    if not s.is_empty:
        b=s.bounds; print(f'u={u:5.1f} v {b[1]:6.2f}..{b[3]:6.2f} width {b[3]-b[1]:5.2f}')
