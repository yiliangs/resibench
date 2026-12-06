import json
exec(open('/tmp/geo.py').read())
exec(open('/home/agent/work/src/plan.py').read())
G=lambda p: list(glob(p))
o={"facade":F,
 "walls":[{"path":[G(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict({"at":G((x,y)),"type":t},**({"unit":u} if u is not None else {})) for x,y,t,u in L],
 "doors":[{"at":G((x,y)),"width":wd,"kind":k} for x,y,wd,k in DR]}
json.dump(o,open('/home/agent/work/layout.json','w'))
print(len(W),len(L),len(DR))
