import json,math,sys
from shapely.geometry import Polygon, box
from shapely import affinity
from shapely.ops import unary_union
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.degrees(math.atan2(-5.95,6.29))
O=affinity.rotate(Polygon(d['outline']),-ang,origin=(0,0))
cores=unary_union([affinity.rotate(Polygon(c['polygon']),-ang,origin=(0,0)) for c in d['cores']])
f=float(sys.argv[4]) if len(sys.argv)>4 else 0.3
inner=O.buffer(-f,join_style=2)
X2,SW,SE=map(float,sys.argv[1:4])
u0=box(-30,0,-10.94,40).union(box(-30,0,SW,22.6))
wl=box(-10.94,22.6,-6.6,24.4).union(box(-8.2,22.6,-6.6,27.8))
u2=box(SW,0,X2,22.6).union(box(-6.6,22.6,X2,40)).union(box(-8.1,27.8,-6.6,40))
el=box(7.3,21.0,11.81,22.35).union(box(7.3,21.0,9.08,27.6))
u3=box(X2,0,SE,21).union(box(X2,21,7.3,40)).union(box(7.3,27.6,8.98,40))
u1=box(11.81,21,30,40).union(box(SE,0,30,21))
for n,g in [('u0',u0),('wl',wl),('u2',u2),('u3',u3),('el',el),('u1',u1)]:
    print(n, round(g.intersection(inner).difference(cores.buffer(0.2,join_style=2)).area,1))
