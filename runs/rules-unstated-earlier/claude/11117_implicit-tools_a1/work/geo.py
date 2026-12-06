import json,math,numpy as np
from shapely.geometry import Polygon
d=json.load(open('in.json'))
P1=np.array([12.94,55.25]);P2=np.array([42.35,7.76])
u=(P2-P1)/np.linalg.norm(P2-P1); v=np.array([-u[1],u[0]])
O=np.array([0.4,47.75])
def loc(p): q=np.array(p)-O; return [round(float(q@u),2),round(float(q@v),2)]
print(u,v)
print([loc(p) for p in d['outline']])
for c in d['cores']: print(c['type'],[loc(p) for p in c['polygon']])
