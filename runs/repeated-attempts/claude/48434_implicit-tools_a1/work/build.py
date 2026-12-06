import json,sys
exec(open('lay.py').read())
def g(p): q=G(p); return [round(q[0],2),round(q[1],2)]
js={"facade":FAC,
 "walls":[{"path":[g(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict({"at":g(p),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in LB],
 "doors":[{"at":g(p),"width":wd,"kind":k} for p,wd,k in DR]}
json.dump(js,open('layout.json','w'))
from check import check
check(js)
