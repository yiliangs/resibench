import json
from build import *
out={"facade":F,"walls":[],"labels":[],"doors":[]}
for p,t in walls: out["walls"].append({"path":[list(toG(q)) for q in p],"thickness":t})
for p,t,u in labels:
    d={"at":list(toG(p)),"type":t}
    if u is not None: d["unit"]=u
    out["labels"].append(d)
for p,wd,k in doors: out["doors"].append({"at":list(toG(p)),"width":wd,"kind":k})
json.dump(out,open('layout.json','w'))
