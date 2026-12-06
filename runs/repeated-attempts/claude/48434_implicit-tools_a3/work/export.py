import json,math
exec(open('build.py').read())
c,s=math.cos(math.radians(ANG)),math.sin(math.radians(ANG))
def g(p): return [round(p[0]*c-p[1]*s,2),round(p[0]*s+p[1]*c,2)]
out={"facade":F,
 "walls":[{"path":[g(p) for p in path],"thickness":th} for path,th in W],
 "labels":[dict(at=g(p),type=ty,**({"unit":u} if u is not None else {})) for p,ty,u in L],
 "doors":[{"at":g(p),"width":wd,"kind":k} for p,wd,k in D]}
open('layout.json','w').write(json.dumps(out))
