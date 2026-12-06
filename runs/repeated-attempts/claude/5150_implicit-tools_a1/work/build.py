from design import *
walls=[]
for path,t,s0,s1 in W:
    path=list(path)
    if s0: path[0]=snap(path[1],path[0])
    if s1: path[-1]=snap(path[-2],path[-1])
    walls.append({"path":[list(toG(p)) for p in path],"thickness":t})
out={"facade":F,"walls":walls,
 "labels":[dict({"at":list(toG(p)),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in LB],
 "doors":[{"at":list(toG(p)),"width":wd,"kind":k} for p,wd,k in DO]}
open('layout.json','w').write(json.dumps(out))
