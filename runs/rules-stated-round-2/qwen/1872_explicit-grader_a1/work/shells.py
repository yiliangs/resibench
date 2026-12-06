import json, math
import numpy as np
from shapely.geometry import Polygon, box, MultiPolygon
from shapely.ops import unary_union
DATA = json.load(open('/home/agent/work/input.json'))
o = np.array([0.0, 31.64]); u = np.array([23.77, -26.72]); u=u/np.linalg.norm(u)
v = np.array([-u[1], u[0]])
if np.dot(np.array([9.64,40.23])-o, v)<0: v=-v
def to_local(p):
    d=np.array(p)-o; return (float(d@u),float(d@v))
outline=Polygon([to_local(p) for p in DATA['outline']]); interior=outline.buffer(-0.3)
cores=[Polygon([to_local(p) for p in c['polygon']]) for c in DATA['cores']]
free=interior.difference(unary_union(cores))
bb=[0,6.4,14.3,21.2,28.3,35.2,42.35]
for i in range(6):
    sh=free.intersection(box(bb[i],-1,bb[i+1],14))
    print('UNIT',i,'s',bb[i],bb[i+1],'area',round(sh.area,2),'type',sh.geom_type)
    geoms=[sh] if sh.geom_type=='Polygon' else list(sh.geoms)
    for g in geoms:
        print('  poly bounds',[round(x,2) for x in g.bounds])
        print('  verts',[[round(x,2) for x in p] for p in g.exterior.coords])
