import json
import build2 as B
from geo import toG
B.make(B.P)
def r(p): return [round(p[0]*0.6-p[1]*0.8,2), round(p[0]*0.8+p[1]*0.6,2)]
out={"facade":B.F,"walls":[],"labels":[],"doors":[]}
import math
for w in B.walls:
    if w['t']==0:
        p=[list(q) for q in w['path']]
        for i,j in ((0,1),(-1,-2)):
            dx=p[i][0]-p[j][0]; dy=p[i][1]-p[j][1]; L=math.hypot(dx,dy)
            p[i]=[p[i][0]+dx/L*0.03, p[i][1]+dy/L*0.03]
        w['path']=p
    out["walls"].append({"path":[r(p) for p in w['path']],"thickness":w['t']})
for L in B.labels:
    d={"at":r(L['at']),"type":L['type']}
    if L['unit'] is not None: d["unit"]=L['unit']
    out["labels"].append(d)
for d in B.doors:
    out["doors"].append({"at":r(d['at']),"width":d['w'],"kind":d['kind']})
json.dump(out,open('layout.json','w'))
print(len(out['walls']),len(out['labels']),len(out['doors']))
