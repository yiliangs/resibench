import json, math
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/input.json').read())
phi = math.radians(7.9)
c, s = math.cos(phi), math.sin(phi)
R = np.array([[c, s], [-s, c]])
def to_local(p): return (R @ np.array(p).T).T
ol = Polygon(to_local(data['outline']))
cores = [Polygon(to_local(k['polygon'])) for k in data['cores']]
free = ol.difference(unary_union(cores))
band = ol.difference(ol.buffer(-0.3))
print('facade band area', band.area)

def slice_net(u0,u1):
    sl = free.intersection(box(-100,u0,100,u1))
    fb = band.intersection(box(-100,u0,100,u1)).area
    return sl.area, fb, sl.area-fb

# candidate boundaries
for name,(u0,u1) in {
 'A':(-2.4,7.402),
 'Bs_18.5':(10.206,18.5),'Bn_18.5':(18.5,27.075),
 'Bs_19.5':(10.206,19.5),'Bn_19.5':(19.5,27.075),
 'Cs_38':(29.859,38.0),'Cn_38':(38.0,46.764),
 'Cs_37':(29.859,37.0),'Cn_37':(37.0,46.764),
 'D':(49.531,59.4),
}.items():
    g,fb,n = slice_net(u0,u1)
    print(f'{name:10s} gross {g:7.2f} facade {fb:6.2f} net~ {n:7.2f} (minus int walls ~4)')
