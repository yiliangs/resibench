import json, math
import numpy as np
from shapely.geometry import Polygon

txt=open('/home/agent/work/prompt.md').read()
line=txt[txt.index('{"floor_id"'):].split('\n')[0]
D=json.loads(line)
O=np.array([0.0,31.64])
d=np.array([28.11,0.0])-O
eu=d/np.linalg.norm(d)
ev=np.array([-eu[1],eu[0]])
def to_uv(P):
    P=np.asarray(P,float)-O
    return np.array([P@eu,P@ev])
def to_xy(u,v):
    return O+np.asarray(u)*eu+np.asarray(v)*ev
if __name__=='__main__':
    print("OUTLINE uv:")
    for p in D['outline']:
        u,v=to_uv(p)
        print(f"  {u:7.3f} {v:7.3f}   xy {p}")
    print("CORES uv:")
    for i,c in enumerate(D['cores']):
        p=c['polygon']
        if isinstance(p,dict): p=p['exterior']
        print(i,c['type'])
        for q in p:
            u,v=to_uv(q)
            print(f"   {u:7.3f} {v:7.3f}")
