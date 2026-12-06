from gen import *
import json,sys
r2=lambda p:[round(Ri(p)[0],2),round(Ri(p)[1],2)]
outj={"facade":0.3,
 "walls":[{"path":[r2(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict(at=r2(p),type=t,**({"unit":u} if u is not None else {})) for p,t,u in labels],
 "doors":[{"at":r2(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(outj,open('layout.json','w'))
