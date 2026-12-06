import json
import build as B_
from geo import tog, d
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
W,L,D=B_.build(B_.pl,B_.pr)
out={"facade":B_.FAC,"walls":[],"labels":[],"doors":[]}
from shapely.geometry import Polygon as _P
from geo import tol as _tol
_Pl=_P([_tol(p) for p in d['outline']]); _In=_Pl.buffer(-B_.FAC,join_style=2)
import math
def ext(path):
    path=[list(p) for p in path]
    for i,j in ((0,1),(-1,-2)):
        a,b=path[i],path[j]
        if not _In.contains(Point(a)): continue   # in facade band
        dx,dy=a[0]-b[0],a[1]-b[1]; n=math.hypot(dx,dy)
        path[i]=[a[0]+dx/n*0.05,a[1]+dy/n*0.05]
    return path
W=[(ext(p),t) for p,t in W]
for path,t in W:
    out["walls"].append({"path":[[round(c,2) for c in tog(p)] for p in path],"thickness":t})
for pt,typ,u in L:
    e={"at":list(tog(pt)),"type":typ}
    if u is not None: e["unit"]=u
    out["labels"].append(e)
for pt,wd,kind in D:
    out["doors"].append({"at":list(tog(pt)),"width":wd,"kind":kind})
open('layout.json','w').write(json.dumps(out))
# verify in global coords
P=Polygon(d['outline']); I=P.buffer(-out['facade'],join_style=2)
cores=[]
for co in d['cores']:
    pp=co['polygon']; cores.append(Polygon(pp['exterior'] if isinstance(pp,dict) else pp))
CU=unary_union(cores)
WU=unary_union([LineString(w['path']).buffer(max(w['thickness'],0.001)/2,cap_style=2,join_style=2) for w in out['walls']])
free=I.difference(WU).difference(CU)
tot={};cov=0
for g in free.geoms:
    ls=[l for l in out['labels'] if g.contains(Point(l['at']))]
    if len(ls)==1:
        u=ls[0].get('unit'); tot[u]=tot.get(u,0)+g.area; cov+=g.area
    elif g.area>0.01: print('unlab/multi',g.area,len(ls))
print({k:round(v,2) for k,v in tot.items()})
print('uncovered frac',(free.area-cov)/P.area, 'walls outside outline', WU.difference(P).area)
print('labels in walls', [l for l in out['labels'] if WU.contains(Point(l['at']))])
