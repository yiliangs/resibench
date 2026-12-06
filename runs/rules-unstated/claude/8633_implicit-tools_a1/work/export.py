import sys, json
sys.argv=['plan','18.75']
import plan as PL
from build import *
r=lambda p:[round(toG(p)[0],2),round(toG(p)[1],2)]
out={"facade":F,
 "walls":[{"path":[r(q) for q in p],"thickness":t} for p,t in PL.walls],
 "labels":[dict(at=r(p),type=t,**({} if u is None else {"unit":u})) for p,t,u in PL.labels],
 "doors":[{"at":r(p),"width":w,"kind":k} for p,w,k in PL.doors]}
json.dump(out,open('layout.json','w'))
