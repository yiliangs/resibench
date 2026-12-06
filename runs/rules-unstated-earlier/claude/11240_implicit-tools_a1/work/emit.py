from build import *
r=lambda p:[round(c,2) for c in bw(p)]
out={"facade":FAC,"walls":[{"path":[r(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict({"at":r(at),"type":typ},**({} if unit is None else {"unit":unit})) for at,typ,unit in labels],
 "doors":[{"at":r(at),"width":w,"kind":k} for at,w,k in doors]}
json.dump(out,open('layout.json','w'))
