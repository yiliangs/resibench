import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

data=json.load(open('/home/agent/work/prompt.md')) if False else None
# extract json from prompt
txt=open('/home/agent/work/prompt.md').read()
s=txt.index('{"floor_id"')
e=txt.index('\n',s)
# find the json block line
line=txt[s:].split('\n')[0]
D=json.loads(line)
outline=np.array(D['outline'])
poly=Polygon(outline)
print("area",poly.area, "plate",D['plate_area'])
print("bounds",poly.bounds)

# long axis from lower edge (0,31.64)->(28.11,0)
O=np.array([0.0,31.64])
d=np.array([28.11,0.0])-O
L=np.linalg.norm(d)
eu=d/L
ev=np.array([-eu[1],eu[0]])  # rotate +90
print("eu",eu,"ev",ev, "angle",math.degrees(math.atan2(eu[1],eu[0])))
def to_uv(P):
    P=np.array(P)-O
    return np.array([P@eu, P@ev])
def to_xy(uv):
    return O+uv[0]*eu+uv[1]*ev

uvout=np.array([to_uv(p) for p in outline])
print("u range",uvout[:,0].min(),uvout[:,0].max())
print("v range",uvout[:,1].min(),uvout[:,1].max())
# cores in uv
for c in D['cores']:
    p=c['polygon']
    if isinstance(p,dict): p=p['exterior']
    uv=np.array([to_uv(q) for q in p])
    print(c['type'], "u",round(uv[:,0].min(),2),round(uv[:,0].max(),2),"v",round(uv[:,1].min(),2),round(uv[:,1].max(),2))
