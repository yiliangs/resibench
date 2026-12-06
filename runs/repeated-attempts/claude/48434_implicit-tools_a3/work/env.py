import json,math
from shapely.geometry import Polygon, box
from shapely import affinity
from shapely.ops import unary_union
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.degrees(math.atan2(-5.95,6.29))
O=affinity.rotate(Polygon(d['outline']),-ang,origin=(0,0))
cores=unary_union([affinity.rotate(Polygon(c['polygon']),-ang,origin=(0,0)) for c in d['cores']])
inner=O.buffer(-0.3,join_style=2)
print('inner',inner.area)
import sys
X2=float(sys.argv[1])
u0=box(-30,0,-10.94,40).union(box(-30,0,-6.6,22.6))
wl=box(-10.94,22.6,-6.6,24.4).union(box(-8.2,22.6,-6.6,27.8))
u2=box(-6.6,0,X2,40).union(box(-8.1,27.8,-6.6,40))
u3=box(X2,0,8.98,40).union(box(8.98,0,13.5,20.9))
el=box(8.98,20.9,13.5,22.35).union(box(11.71,20.9,13.5,27.6))
u1=box(13.5,0,30,40).union(box(11.81,27.6,13.5,40))
for n,g in [('u0',u0),('wl',wl),('u2',u2),('u3',u3),('el',el),('u1',u1)]:
    print(n, round(g.intersection(inner).difference(cores.buffer(0.2,join_style=2)).area,1))
