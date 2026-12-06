import json,pickle
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize,polylabel
import numpy as np
exec(open('build.py').read().split('# output')[0].split("d=json.load")[0])
rooms,outj=pickle.load(open('st.pkl','rb'))
d=json.load(open('in.json'))
P1=np.array([12.94,55.25]);P2=np.array([42.35,7.76])
u=(P2-P1)/np.linalg.norm(P2-P1); v=np.array([-u[1],u[0]]);O=np.array([0.4,47.75])
glob=lambda p:[round(float((O+p[0]*u+p[1]*v)[0]),2),round(float((O+p[0]*u+p[1]*v)[1]),2)]
from shapely import affinity
for un,t,p in rooms:
    q=p.buffer(-0.35)
    if q.geom_type!='Polygon': q=max(q.geoms,key=lambda g:g.area)
    c=polylabel(q,0.01)
    lb={'at':glob((c.x,c.y)),'type':t}
    if un is not None: lb['unit']=un
    outj['labels'].append(lb)
json.dump(outj,open('layout.json','w'))
