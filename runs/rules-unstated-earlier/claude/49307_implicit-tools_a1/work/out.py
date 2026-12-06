exec(open('/home/agent/work/build.py').read())
import json
G=lambda p:[round(x,2) for x in toG(p)]
o={"facade":F,
 "walls":[{"path":[G(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict({"at":G(p),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in labels],
 "doors":[{"at":G(p),"width":w,"kind":k} for p,w,k in doors]}
open('/home/agent/work/layout.json','w').write(json.dumps(o))
