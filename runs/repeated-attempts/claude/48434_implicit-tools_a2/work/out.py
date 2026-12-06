import json
from build import *
o={"facade":FAC,"walls":[],"labels":[],"doors":[]}
for pts,t in walls:
    o["walls"].append({"path":[list(tog(p)) for p in pts],"thickness":t})
for p,t,u in labels:
    e={"at":list(tog(p)),"type":t}
    if u is not None: e["unit"]=u
    o["labels"].append(e)
for p,w,k in doors: o["doors"].append({"at":list(tog(p)),"width":w,"kind":k})
json.dump(o,open('layout.json','w'))
