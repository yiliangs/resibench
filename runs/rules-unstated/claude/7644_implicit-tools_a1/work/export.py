import json
from lib import *
import layout as LY
r=lambda p:[round(v,2) for v in back(p)]
walls=[]
for path,t in LY.W:
    for seg in clipw(path):
        walls.append({"path":[r(p) for p in seg],"thickness":t})
labels=[]
for pt,t,u in LY.L:
    e={"at":r(pt),"type":t}
    if u is not None: e["unit"]=u
    labels.append(e)
doors=[{"at":r(pt),"width":w,"kind":k} for pt,w,k in LY.D]
json.dump({"facade":FAC,"walls":walls,"labels":labels,"doors":doors},open('layout.json','w'))
